"""Small, deterministic P3 experiment. Training selection precedes test loading.

Each event is one hypothetical failed station and one start time. Events are
alternative counterfactuals, never simultaneous failures or independent samples.
"""
from pathlib import Path
import hashlib
import json
import platform
import subprocess
import sys
import numpy as np
import pandas as pd
from model import represent, stable_top_k

ROOT = Path(__file__).resolve().parents[1]
METHODS = ('daily', 'hourly', 'five_min', 'total_service', 'device_count', 'fixed_random')
RESOLUTION_METHOD = {1440: 'daily', 60: 'hourly', 5: 'five_min'}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding='utf-8')


def verify_inputs(root=ROOT):
    manifest = json.loads((root/'data/metadata/manifest.json').read_text(encoding='utf-8'))
    records = {}
    for m in manifest['members']:
        path = root/f'data/raw/{m["station_id"]}.csv'
        observed = sha256(path)
        if observed != m['subset_sha256']:
            raise ValueError(f'Source sample checksum mismatch: {path.name}')
        records[str(path.relative_to(root))] = observed
    for name, info in manifest['metadata'].items():
        path = root/'data/metadata'/name
        observed = sha256(path)
        if observed != info['sha256']:
            raise ValueError(f'Metadata checksum mismatch: {name}')
        records[str(path.relative_to(root))] = observed
    return records


def read_period(stations, start, end, root=ROOT):
    """Strict complete five-minute panel; there is no missing-to-zero conversion."""
    index = pd.date_range(start, end, freq='5min', inclusive='left')
    if not len(index) or len(index) % 288:
        raise ValueError('Period must contain complete calendar days')
    service, idle = [], []
    for row in stations.itertuples(index=False):
        f = pd.read_csv(root/f'data/raw/{row.station_id}.csv', parse_dates=['time'])
        f = f.loc[(f.time >= pd.Timestamp(start)) & (f.time < pd.Timestamp(end))].sort_values('time')
        if len(f) != len(index) or not pd.DatetimeIndex(f.time).equals(index):
            raise ValueError(f'Incomplete/duplicate time grid for {row.station_id}')
        x = f.duration.to_numpy(float)
        a = f.idle.to_numpy(float)/12
        if not np.isfinite(x).all() or not np.isfinite(a).all() or (x < 0).any() or (a < 0).any():
            raise ValueError('Missing/invalid service or capacity')
        if (x+a > int(row.charge_count)/12+1e-8).any():
            raise ValueError('Service plus idle exceeds physical device-time budget')
        service.append(x); idle.append(a)
    return index, np.asarray(service), np.asarray(idle)


def distance_matrix(stations):
    lat = np.deg2rad(stations.latitude.to_numpy(float))
    lon = np.deg2rad(stations.longitude.to_numpy(float))
    dlat = lat[:, None]-lat[None, :]
    dlon = lon[:, None]-lon[None, :]
    a = np.sin(dlat/2)**2 + np.cos(lat[:, None])*np.cos(lat[None, :])*np.sin(dlon/2)**2
    return 6371.0088*2*np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def adjacency(distances, radius):
    if radius < 0 or not np.isfinite(distances).all():
        raise ValueError('Invalid geometric neighborhood')
    mask = distances <= radius
    np.fill_diagonal(mask, False)
    return mask


def start_indices(index, normal_minutes, minute_range=None):
    if normal_minutes <= 0 or normal_minutes % 5:
        raise ValueError('Repair duration must be a positive five-minute multiple')
    starts = np.arange(len(index)-normal_minutes//5+1, dtype=int)
    if minute_range is not None:
        minutes = index[starts].hour*60+index[starts].minute
        starts = starts[(minutes >= minute_range[0]) & (minutes < minute_range[1])]
    if not len(starts):
        raise ValueError('No complete outage windows')
    return starts


def residual_service(service, idle, neighbors, rho):
    x = np.asarray(service, float); a = np.asarray(idle, float)
    if x.ndim != 2 or a.shape != x.shape or neighbors.shape != (len(x), len(x)):
        raise ValueError('Service/capacity/neighborhood dimensions')
    if np.diag(neighbors).any():
        raise ValueError('Failed station cannot be its own alternative')
    if not 0 <= rho <= 1 or not np.isfinite(x).all() or not np.isfinite(a).all():
        raise ValueError('Invalid share or missing values')
    if (x < 0).any() or (a < 0).any():
        raise ValueError('Negative service or capacity')
    # A boolean adjacency counts each alternative once in a SINGLE-source event.
    capacity = rho * (neighbors.astype(float) @ a)
    transferred = np.minimum(x, capacity)
    if (transferred > capacity+1e-10).any() or (transferred > x+1e-10).any():
        raise AssertionError('Capacity allocation failed')
    return x-transferred


def event_losses(residual, starts, normal_minutes=120, fast_minutes=30):
    e = np.asarray(residual, float); s = np.asarray(starts, int)
    if not 0 < fast_minutes < normal_minutes or normal_minutes % 5 or fast_minutes % 5:
        raise ValueError('Repair duration ordering or grid')
    n, f = normal_minutes//5, fast_minutes//5
    if e.ndim != 2 or not np.isfinite(e).all() or (e < 0).any():
        raise ValueError('Invalid residual service')
    if not len(s) or s.min() < 0 or s.max()+n > e.shape[1]:
        raise ValueError('Window outside observed support')
    cs = np.pad(e.cumsum(axis=1), ((0, 0), (1, 0)))
    normal = cs[:, s+n]-cs[:, s]
    # Summing the saved interval directly avoids cancellation of two losses.
    gain = cs[:, s+n]-cs[:, s+f]
    if (gain < -1e-9).any() or (gain > normal+1e-9).any():
        raise AssertionError('Invalid avoided loss')
    return normal, gain


def coverage_weights(length, starts, normal_minutes=120, fast_minutes=30):
    delta = np.zeros(length+1, dtype=np.int64)
    np.add.at(delta, np.asarray(starts)+fast_minutes//5, 1)
    np.add.at(delta, np.asarray(starts)+normal_minutes//5, -1)
    return delta.cumsum()[:-1]


def main_case_fields(case):
    return {k: case[k] for k in ('case_id', 'station_scope', 'station_count', 'radius_km', 'capacity_share', 'start_regime')}


def make_training_selections(stations, index, x, a, config):
    ids_all = stations.station_id.to_numpy(int)
    distances = distance_matrix(stations)
    permutation = np.random.default_rng(config['random_selection_seed']).permutation(ids_all).tolist()
    cases, score_rows, diagnostic_rows = [], [], []
    for scope, excluded in config['station_scopes'].items():
        mask = ~np.isin(ids_all, excluded)
        ids = ids_all[mask]
        xs, aa = x[mask], a[mask]
        dist = distances[np.ix_(mask, mask)]
        scoped_random = [sid for sid in permutation if sid in set(ids.tolist())]
        random_rank = {sid: len(ids)-r for r, sid in enumerate(scoped_random)}
        representations = {r: (represent(xs, r), represent(aa, r)) for r in config['resolutions_minutes']}
        for radius in config['radii_km']:
            neighbors = adjacency(dist, radius)
            for rho in config['capacity_shares']:
                represented_residuals = {r: residual_service(z, b, neighbors, rho) for r, (z, b) in representations.items()}
                for r, residual in represented_residuals.items():
                    for i, sid in enumerate(ids):
                        diagnostic_rows.append({'station_scope':scope, 'radius_km':radius, 'capacity_share':rho,
                            'resolution_minutes':r, 'station_id':int(sid), 'neighbor_count':int(neighbors[i].sum()),
                            'training_residual_device_hours':float(residual[i].sum()),
                            'training_residual_difference_from_5min':float((residual[i]-represented_residuals[5][i]).sum())})
                for regime, minute_range in config['start_regimes'].items():
                    starts = start_indices(index, config['normal_repair_minutes'], minute_range)
                    case_id = f'{scope}_R{radius:g}_rho{rho:g}_{regime}'
                    case = {'case_id':case_id, 'station_scope':scope, 'station_count':len(ids), 'radius_km':radius,
                            'capacity_share':rho, 'start_regime':regime, 'training_start_count':len(starts), 'selections':{}}
                    scores = {}
                    units = {}
                    for r in config['resolutions_minutes']:
                        _, gain = event_losses(represented_residuals[r], starts, config['normal_repair_minutes'], config['fast_repair_minutes'])
                        method = RESOLUTION_METHOD[r]
                        scores[method] = gain.mean(axis=1)
                        units[method] = 'expected_saved_device_hours_if_this_station_fails'
                    scores['total_service'] = xs.sum(axis=1); units['total_service'] = 'training_device_hours'
                    scores['device_count'] = stations.loc[mask, 'charge_count'].to_numpy(float); units['device_count'] = 'devices'
                    scores['fixed_random'] = np.array([random_rank[int(sid)] for sid in ids]); units['fixed_random'] = 'fixed_random_priority'
                    for method in METHODS:
                        ordered = stable_top_k(scores[method], ids.tolist(), len(ids))
                        selected = ordered[:config['priority_station_count']]
                        case['selections'][method] = [int(sid) for sid in selected]
                        ranks = {sid:j+1 for j, sid in enumerate(ordered)}
                        for sid, score in zip(ids, scores[method]):
                            score_rows.append({**main_case_fields(case), 'method':method, 'station_id':int(sid),
                                'selection_score':float(score), 'score_unit':units[method], 'rank':ranks[int(sid)],
                                'selected':int(sid) in selected})
                    cases.append(case)
    return cases, pd.DataFrame(score_rows), pd.DataFrame(diagnostic_rows), permutation


def negative_controls(stations, index, x, config):
    rows=[]; max_periodic_error=0.; max_decomposition_error=0.
    starts = start_indices(index, config['normal_repair_minutes'])
    weights = coverage_weights(len(index), starts, config['normal_repair_minutes'], config['fast_repair_minutes'])
    saved_bins = (config['normal_repair_minutes']-config['fast_repair_minutes'])//5
    core = saved_bins*x.sum(axis=1)/len(index)
    fine_score = event_losses(x, starts, config['normal_repair_minutes'], config['fast_repair_minutes'])[1].mean(axis=1)
    periodic_ranks = []
    finite_ranks = []
    for r in config['resolutions_minutes']:
        z=represent(x,r)
        # Periodic closure is ONLY an algebraic diagnostic, never test scenarios.
        extended=np.concatenate([z,z[:,:config['normal_repair_minutes']//5-1]],axis=1)
        periodic=event_losses(extended,np.arange(len(index)),config['normal_repair_minutes'],config['fast_repair_minutes'])[1].mean(axis=1)
        finite=event_losses(z,starts,config['normal_repair_minutes'],config['fast_repair_minutes'])[1].mean(axis=1)
        weighted=(z@weights)/len(starts)
        predicted_diff=((z-x)@weights)/len(starts)
        max_periodic_error=max(max_periodic_error,float(np.max(np.abs(periodic-core))))
        max_decomposition_error=max(max_decomposition_error,float(np.max(np.abs(weighted-finite))),float(np.max(np.abs(predicted_diff-(finite-fine_score)))))
        periodic_ranks.append(stable_top_k(periodic,stations.station_id.tolist(),len(stations)))
        finite_ranks.append(stable_top_k(finite,stations.station_id.tolist(),len(stations)))
        for i,sid in enumerate(stations.station_id):
            rows.append({'station_id':int(sid),'resolution_minutes':r,'periodic_score':float(periodic[i]),
                'theoretical_invariant_score':float(core[i]),'finite_score':float(finite[i]),
                'finite_boundary_component':float(finite[i]-core[i]),
                'finite_difference_from_5min':float(finite[i]-fine_score[i]),
                'difference_explained_by_coverage_weights':float(predicted_diff[i])})
    tol=config['numeric_tolerance_device_hours']
    summary={'periodic_no_transfer_equal_scores_pass':max_periodic_error<tol,
        'periodic_no_transfer_identical_full_ranking':all(r==periodic_ranks[0] for r in periodic_ranks),
        'finite_boundary_decomposition_pass':max_decomposition_error<tol,
        'periodic_max_error_device_hours':max_periodic_error,
        'finite_decomposition_max_error_device_hours':max_decomposition_error,
        'finite_no_transfer_identical_full_ranking':all(r==finite_ranks[0] for r in finite_ranks),
        'finite_start_count':len(starts),'periodic_control_start_count':len(index),
        'periodic_control_used_for_empirical_performance':False,
        'tolerance_device_hours':tol}
    if not summary['periodic_no_transfer_equal_scores_pass'] or not summary['periodic_no_transfer_identical_full_ranking'] or not summary['finite_boundary_decomposition_pass']:
        raise AssertionError('Negative control failed')
    return pd.DataFrame(rows),pd.DataFrame({'time':index.astype(str),'saved_interval_coverage_count':weights}),summary


def evaluate_cases(cases, stations, index, x, a, config):
    ids_all=stations.station_id.to_numpy(int); dist_all=distance_matrix(stations)
    rows=[]; daily=[]; station_losses=[]
    for case in cases:
        excluded=config['station_scopes'][case['station_scope']]
        mask=~np.isin(ids_all,excluded); ids=ids_all[mask]
        neighbors=adjacency(dist_all[np.ix_(mask,mask)],case['radius_km'])
        e=residual_service(x[mask],a[mask],neighbors,case['capacity_share'])
        starts=start_indices(index,config['normal_repair_minutes'],config['start_regimes'][case['start_regime']])
        normal,gain=event_losses(e,starts,config['normal_repair_minutes'],config['fast_repair_minutes'])
        baseline=float(normal.sum()); count=int(normal.size)
        dates=np.asarray(index[starts].strftime('%Y-%m-%d'))
        common_source=~np.isin(ids,[1063,1068,1088])
        for j,sid in enumerate(ids):
            station_losses.append({**main_case_fields(case),'failed_station_id':int(sid),
                'test_start_count':len(starts),'unprioritized_loss_sum_device_hours':float(normal[j].sum()),
                'preventable_loss_sum_device_hours':float(gain[j].sum()),
                'mean_preventable_loss_if_station_fails':float(gain[j].mean())})
        for method in METHODS:
            selected=case['selections'][method]; selected_mask=np.isin(ids,selected)
            prevented=gain[selected_mask].sum(axis=0)
            total=float(prevented.sum())
            row={**main_case_fields(case),'method':method,'selected_station_ids':','.join(map(str,selected)),
                'training_start_count':case['training_start_count'],'test_start_count':len(starts),
                'scenario_count':count,'test_days':len(np.unique(dates)),
                'unprioritized_loss_scenario_sum_device_hours':baseline,
                'prevented_loss_scenario_sum_device_hours':total,
                'remaining_loss_scenario_sum_device_hours':baseline-total,
                'expected_prevented_device_hours_per_outage':total/count,
                'improvement_fraction':total/baseline if baseline>1e-12 else np.nan,
                'common27_scenario_count':int(common_source.sum()*len(starts)),
                'common27_unprioritized_loss_sum_device_hours':float(normal[common_source].sum()),
                'common27_prevented_loss_sum_device_hours':float(gain[selected_mask & common_source].sum())}
            rows.append(row)
            for day in np.unique(dates):
                m=dates==day
                daily.append({**main_case_fields(case),'method':method,'date':day,
                    'start_count':int(m.sum()),'scenario_count':int(m.sum()*len(ids)),
                    'unprioritized_loss_device_hours':float(normal[:,m].sum()),
                    'prevented_loss_device_hours':float(prevented[m].sum())})
    return pd.DataFrame(rows),pd.DataFrame(daily),pd.DataFrame(station_losses)


def tie_sensitivity_cases(cases,scores):
    """Post-hoc method sensitivity; all tie-breaking data remain training-only."""
    from copy import deepcopy
    alternative=deepcopy(cases)
    audits=[]
    for case in alternative:
        g=scores[scores.case_id==case['case_id']]
        totals=g[g.method=='total_service'].set_index('station_id').selection_score.to_dict()
        for method in ('daily','hourly','five_min'):
            m=g[g.method==method].copy()
            values=m.set_index('station_id').selection_score.to_dict()
            ordered=sorted(values,key=lambda sid:(-round(values[sid],10),-round(totals[sid],10),int(sid)))
            k=len(case['selections'][method]);threshold=round(values[ordered[k-1]],10)
            original=case['selections'][method]
            selected=[int(sid) for sid in ordered[:k]]
            audits.append({**main_case_fields(case),'method':method,
                'positive_score_stations':sum(round(v,10)>0 for v in values.values()),
                'stations_tied_at_selection_cutoff':sum(round(v,10)==threshold for v in values.values()),
                'cutoff_score':threshold,'primary_selected_stations':','.join(map(str,original)),
                'training_total_tiebreak_selected_stations':','.join(map(str,selected)),
                'post_hoc_diagnostic':True,'test_values_used_for_tiebreak':False})
            case['selections'][method]=selected
    return alternative,pd.DataFrame(audits)


def paired_block_comparisons(daily,config):
    dates=sorted(daily.date.unique())
    b=config['bootstrap_block_days']
    if len(dates)%b:raise ValueError('Equal complete day blocks required')
    nblocks=len(dates)//b
    draws=np.random.default_rng(config['bootstrap_seed']).integers(0,nblocks,size=(config['bootstrap_replicates'],nblocks))
    results=[]
    for cid,g in daily.groupby('case_id',sort=True):
        fine=g[g.method=='five_min'].set_index('date').loc[dates]
        base=fine.unprioritized_loss_device_hours.to_numpy().reshape(nblocks,b).sum(axis=1)
        counts=fine.scenario_count.to_numpy().reshape(nblocks,b).sum(axis=1)
        for other in ('daily','hourly','total_service','device_count','fixed_random'):
            comparator=g[g.method==other].set_index('date').loc[dates]
            if not np.array_equal(fine.scenario_count,comparator.scenario_count):raise AssertionError('Unpaired scenarios')
            delta=(fine.prevented_loss_device_hours.to_numpy()-comparator.prevented_loss_device_hours.to_numpy()).reshape(nblocks,b).sum(axis=1)
            samples=delta[draws].sum(axis=1)/counts[draws].sum(axis=1)
            denom=base[draws].sum(axis=1)
            pp=np.divide(100*delta[draws].sum(axis=1),denom,out=np.full(len(draws),np.nan),where=denom>1e-12)
            def quantiles(v):
                v=v[np.isfinite(v)]
                return np.quantile(v,[.025,.975]).tolist() if len(v) else [np.nan,np.nan]
            lo,hi=quantiles(samples); pl,ph=quantiles(pp)
            case_fields={k:fine.iloc[0][k] for k in ('station_scope','station_count','radius_km','capacity_share','start_regime')}
            results.append({'case_id':cid,**case_fields,'comparison':'five_min_minus_'+other,
                'difference_expected_device_hours_per_outage':float(delta.sum()/counts.sum()),
                'ci95_lower_device_hours_per_outage':lo,'ci95_upper_device_hours_per_outage':hi,
                'improvement_difference_percentage_points':float(100*delta.sum()/base.sum()) if base.sum()>1e-12 else np.nan,
                'ci95_lower_percentage_points':pl,'ci95_upper_percentage_points':ph,
                'block_days':b,'blocks':nblocks,'bootstrap_replicates':config['bootstrap_replicates'],
                'bootstrap_seed':config['bootstrap_seed'],'exploratory_not_equivalence_test':True})
    return pd.DataFrame(results)


def compare_zero_station_sensitivity(results):
    keys=['radius_km','capacity_share','start_regime','method']
    merged=results[results.station_scope=='all_30'].merge(results[results.station_scope=='exclude_zero_27'],on=keys,suffixes=('_30','_27'),validate='one_to_one')
    rows=[]
    for d in merged.to_dict('records'):
        denom=d['common27_scenario_count_30']
        if denom!=d['common27_scenario_count_27']:raise AssertionError('Common source events differ')
        rows.append({**{k:d[k] for k in keys},'selected_stations_30':d['selected_station_ids_30'],'selected_stations_27':d['selected_station_ids_27'],
            'same_selected_set':set(d['selected_station_ids_30'].split(','))==set(d['selected_station_ids_27'].split(',')),
            'common27_scenario_count':denom,
            'common27_prevented_sum_with_30_network':d['common27_prevented_loss_sum_device_hours_30'],
            'common27_prevented_sum_with_27_network':d['common27_prevented_loss_sum_device_hours_27'],
            'common27_prevented_change_per_outage':(d['common27_prevented_loss_sum_device_hours_27']-d['common27_prevented_loss_sum_device_hours_30'])/denom,
            'common27_unprioritized_change_per_outage':(d['common27_unprioritized_loss_sum_device_hours_27']-d['common27_unprioritized_loss_sum_device_hours_30'])/denom})
    return pd.DataFrame(rows)


def check_no_transfer_radius_invariance(results,tol):
    for _,g in results[results.capacity_share==0].groupby(['station_scope','start_regime','method']):
        if g.selected_station_ids.nunique()!=1:raise AssertionError('Radius changed no-transfer choice')
        if np.ptp(g.prevented_loss_scenario_sum_device_hours.to_numpy())>tol:raise AssertionError('Radius changed no-transfer performance')
    return True


def run(config_path=ROOT/'config/p3_pilot.json'):
    config_path=Path(config_path)
    config=json.loads(config_path.read_text(encoding='utf-8'))
    if config['bin_minutes']!=5 or config['wrap_observed_periods']:
        raise ValueError('Unsupported interval or observed-period wrapping')
    if pd.Timestamp(config['train_end_exclusive'])>pd.Timestamp(config['test_start']):
        raise ValueError('Training/test overlap')
    if config['tie_decimals']!=10:raise ValueError('Tie rule differs from P2')
    input_hashes=verify_inputs()
    out=ROOT/'outputs/p3';out.mkdir(parents=True,exist_ok=True)
    stations=pd.read_csv(ROOT/'data/metadata/pilot_stations.csv').sort_values('station_id').reset_index(drop=True)
    train_index,x,a=read_period(stations,config['train_start'],config['train_end_exclusive'])
    cases,scores,capacity_diagnostics,permutation=make_training_selections(stations,train_index,x,a,config)
    frozen={'config_sha256':sha256(config_path),'protocol_sha256':sha256(ROOT/'docs/P3_protokol.md'),
        'train_start':config['train_start'],'train_end_exclusive':config['train_end_exclusive'],
        'test_data_loaded_at_selection_time':False,'random_selection_seed':config['random_selection_seed'],
        'fixed_random_permutation':permutation,'cases':cases}
    write_json(out/'selection_frozen.json',frozen)
    frozen_hash=sha256(out/'selection_frozen.json')
    tie_cases,tie_audit=tie_sensitivity_cases(cases,scores)
    write_json(out/'tie_selection_frozen.json',{'post_hoc_diagnostic':True,'test_data_loaded_at_selection_time':False,
        'rule':'score rounded to 10 decimals, training total rounded to 10 decimals, smaller station id',
        'amendment_sha256':sha256(ROOT/'docs/P3_esitlik_kontrolu.md'),'cases':tie_cases})
    tie_frozen_hash=sha256(out/'tie_selection_frozen.json')
    scores.to_csv(out/'training_scores.csv',index=False)
    capacity_diagnostics.to_csv(out/'training_capacity_diagnostics.csv',index=False)
    neg,coverage,negative=negative_controls(stations,train_index,x,config)
    neg.to_csv(out/'negative_controls.csv',index=False);coverage.to_csv(out/'training_boundary_weights.csv',index=False)
    diagnostics=[]
    for i,sid in enumerate(stations.station_id):
        hourly=x[i].reshape(-1,12)
        positive=hourly.mean(axis=1)>0
        peak_ratio=hourly.max(axis=1)[positive]/hourly.mean(axis=1)[positive]
        for r in config['resolutions_minutes']:
            z=represent(x[i],r)
            diagnostics.append({'station_id':int(sid),'resolution_minutes':r,
                'training_total_device_hours':float(x[i].sum()),
                'sum_absolute_profile_change_device_hours':float(np.abs(z-x[i]).sum()),
                'p95_within_hour_peak_to_mean_ratio':float(np.quantile(peak_ratio,.95)) if len(peak_ratio) else np.nan,
                'zero_duration_fraction':float((x[i]==0).mean())})
    pd.DataFrame(diagnostics).to_csv(out/'training_temporal_diagnostics.csv',index=False)
    decisions=[{'station_scope':scope,'station_id':int(sid),'included':int(sid) not in excluded,
                'reason':'main_sample_retained' if not excluded else ('declared_zero_duration_sensitivity' if int(sid) in excluded else 'retained_same_station')} for scope,excluded in config['station_scopes'].items() for sid in stations.station_id]
    pd.DataFrame(decisions).to_csv(out/'station_scope_decisions.csv',index=False)
    # Test values become available only AFTER all training choices are serialized.
    test_index,xt,at=read_period(stations,config['test_start'],config['test_end_exclusive'])
    results,daily,station_losses=evaluate_cases(cases,stations,test_index,xt,at,config)
    tie_results,_,_=evaluate_cases(tie_cases,stations,test_index,xt,at,config)
    tie_results=tie_results[tie_results.method.isin(['daily','hourly','five_min'])]
    tie_results=tie_results.merge(tie_audit,on=['case_id','station_scope','station_count','radius_km','capacity_share','start_regime','method'],validate='one_to_one')
    if sha256(out/'selection_frozen.json')!=frozen_hash:raise AssertionError('Selections changed during evaluation')
    if sha256(out/'tie_selection_frozen.json')!=tie_frozen_hash:raise AssertionError('Tie selections changed during evaluation')
    negative['rho_zero_radius_invariance_pass']=check_no_transfer_radius_invariance(results,config['numeric_tolerance_device_hours'])
    comparisons=paired_block_comparisons(daily,config)
    zero_sensitivity=compare_zero_station_sensitivity(results)
    results.to_csv(out/'results.csv',index=False);daily.to_csv(out/'daily_results.csv',index=False)
    comparisons.to_csv(out/'paired_block_comparisons.csv',index=False)
    zero_sensitivity.to_csv(out/'zero_station_sensitivity.csv',index=False)
    station_losses.to_csv(out/'station_event_losses.csv',index=False)
    tie_results.to_csv(out/'tie_sensitivity.csv',index=False)
    write_json(out/'negative_control_summary.json',negative)
    time_rows=[]
    for period,index in [('training',train_index),('evaluation',test_index)]:
        for regime,mrange in config['start_regimes'].items():
            starts=start_indices(index,config['normal_repair_minutes'],mrange)
            dates=index[starts].strftime('%Y-%m-%d')
            for day in sorted(set(dates)):
                time_rows.append({'period':period,'start_regime':regime,'date':day,'complete_start_count':int((dates==day).sum()),'wrap_used':False})
    pd.DataFrame(time_rows).to_csv(out/'outage_start_audit.csv',index=False)
    dist=distance_matrix(stations)
    neighbor_rows=[{'station_i':int(stations.station_id.iloc[i]),'station_j':int(stations.station_id.iloc[j]),'geometric_distance_km':float(dist[i,j]),'within_1km':bool(dist[i,j]<=1),'within_2km':bool(dist[i,j]<=2),'within_3km':bool(dist[i,j]<=3)} for i in range(len(stations)) for j in range(i+1,len(stations))]
    pd.DataFrame(neighbor_rows).to_csv(out/'geometric_neighbors.csv',index=False)
    main_mask=np.ones(len(results),dtype=bool)
    for k,v in config['main_case'].items():main_mask &= results[k].eq(v).to_numpy()
    summary={'protocol_version':config['protocol_version'],'scope':'limited_P3_only_P4_P5_not_run',
        'case_count':len(cases),'methods_per_case':len(METHODS),'result_rows':len(results),'evaluation_days':len(test_index)//288,
        'all_selections_frozen_before_test_load':True,'selection_frozen_sha256':frozen_hash,
        'negative_controls':negative,'main_results':json.loads(results.loc[main_mask].to_json(orient='records')),
        'interpretation':'Scenario sums enumerate overlapping alternative events; not realized 14-day service. No annual generalization.'}
    write_json(out/'summary.json',summary)
    try:
        git=subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,text=True,capture_output=True)
        status=subprocess.run(['git','status','--porcelain'],cwd=ROOT,text=True,capture_output=True)
        git_commit=git.stdout.strip() if git.returncode==0 else None
        git_dirty=bool(status.stdout.strip()) if status.returncode==0 else None
    except OSError:
        # A downloaded ZIP also runs on a computer without the Git executable.
        git_commit=None;git_dirty=None
    code_paths=[ROOT/'run.py',ROOT/'run_p3.py',*sorted((ROOT/'src').glob('*.py')),*sorted((ROOT/'tests_p3').glob('*.py'))]
    metadata={'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'pandas':pd.__version__,
        'git_base_commit':git_commit,'git_worktree_has_changes':git_dirty,
        'code_sha256':{str(p.relative_to(ROOT)):sha256(p) for p in code_paths},'input_sha256':input_hashes,
        'config_sha256':sha256(config_path),'protocol_sha256':sha256(ROOT/'docs/P3_protokol.md'),
        'random_selection_seed':config['random_selection_seed'],'bootstrap_seed':config['bootstrap_seed'],
        'selection_frozen_sha256':frozen_hash,'observed_periods_wrapped':False,
        'tie_sensitivity_is_post_hoc':True,'tie_selection_frozen_sha256':tie_frozen_hash,
        'real_outages_observed':False,'duration_is_derived_service_indicator':True}
    write_json(out/'run_metadata.json',metadata)
    print(json.dumps(summary,indent=2,ensure_ascii=False))
    return summary


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'config/p3_pilot.json')
