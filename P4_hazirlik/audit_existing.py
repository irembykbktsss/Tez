"""Read-only P3 output/static-metadata audit. Does not run P4 or load time series.

Usage: python audit_existing.py --repo /path/to/Tez --out ./evidence
Python 3.12+, standard library only. All source files remain unchanged.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess
from datetime import datetime, timezone

PACKAGE = Path(__file__).resolve().parent


def source_files(repo):
    """Use Git provenance when available; also accept an extracted repository ZIP."""
    try:
        top = subprocess.check_output(
            ['git', '-C', str(repo), 'rev-parse', '--show-toplevel'],
            text=True, stderr=subprocess.DEVNULL).strip()
        if Path(top).resolve() != repo:
            raise ValueError('Parent directory is a different Git repository.')
        commit = subprocess.check_output(
            ['git', '-C', str(repo), 'rev-parse', 'HEAD'],
            text=True, stderr=subprocess.DEVNULL).strip()
        paths = subprocess.check_output(
            ['git', '-C', str(repo), 'ls-files', 'urbanev_p1_p2'],
            text=True, stderr=subprocess.DEVNULL).splitlines()
        if not paths:
            raise ValueError('Scientific project is not tracked here.')
        return sorted(paths), commit, 'git_tracked_files'
    except (OSError, ValueError, subprocess.CalledProcessError):
        ignored = {'.git', '.venv', 'venv', '__pycache__', '.pytest_cache', '.mypy_cache'}
        paths = sorted(p.relative_to(repo).as_posix()
                       for p in (repo / 'urbanev_p1_p2').rglob('*')
                       if p.is_file() and not ignored.intersection(p.parts)
                       and p.suffix not in {'.pyc', '.pyo'})
        return paths, None, 'filesystem_without_git_provenance'


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path, rows):
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def distance(a, b):
    lat1, lat2 = map(math.radians, (float(a['latitude']), float(b['latitude'])))
    dl = math.radians(float(a['longitude']) - float(b['longitude']))
    x = math.sin((lat1-lat2)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dl/2)**2
    return 6371.0088 * 2 * math.asin(math.sqrt(min(1., max(0., x))))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', type=Path, default=PACKAGE.parent)
    ap.add_argument('--out', type=Path, default=PACKAGE / 'evidence_reproduced')
    args = ap.parse_args()
    args.repo = args.repo.resolve()
    root = args.repo / 'urbanev_p1_p2'
    required = ['data/metadata/station_information.csv', 'data/metadata/pile_rated_power.csv',
                'data/metadata/archive_index.json', 'data/metadata/pilot_stations.csv',
                'outputs/p3/results.csv', 'outputs/p3/tie_sensitivity.csv',
                'outputs/p3/station_event_losses.csv']
    missing = [name for name in required if not (root / name).is_file()]
    if missing:
        ap.error('P3 kaynaklari bulunamadi. --repo, urbanev_p1_p2 klasorunu iceren Tez dizini olmali. Eksik: ' + ', '.join(missing))
    out = args.out.resolve()
    if out.is_relative_to(root) or out == PACKAGE / 'evidence':
        ap.error('Cikti icin P3 veya referans evidence klasoru kullanilamaz. evidence_reproduced gibi ayri bir klasor secin.')
    out.mkdir(parents=True, exist_ok=True)
    # Hash the entire tracked scientific project before and after the audit.
    tracked, commit, enumeration = source_files(args.repo)
    before = {p: sha(args.repo / p) for p in tracked if (args.repo / p).is_file()}
    meta = root/'data/metadata'
    stations = read_csv(meta/'station_information.csv')
    piles = read_csv(meta/'pile_rated_power.csv')
    index = json.loads((meta/'archive_index.json').read_text())
    entries = index['entries']
    # Archive-index field names are read without fetching any member.
    if isinstance(entries, dict):
        names = set(entries)
    else:
        names = {e.get('filename', e.get('name', e.get('member', ''))) for e in entries}
    groups = {}
    for p in piles:
        try:
            sid = int(float(p['station_id']))
        except (ValueError, TypeError):
            continue
        groups.setdefault(sid, []).append(p)
    eligible = []
    provider_eligible = []
    provider_audit = []
    for s in stations:
        sid = int(s['station_id']); g = groups.get(sid, [])
        n = int(s['charge_count'])
        ids = [p.get('pile_id', p.get('pileNo', '')) for p in g]
        has_raw = any(nm.endswith(f'/station-raw/charge_5min/{sid}.csv') or nm.endswith(f'_station-raw/charge_5min/{sid}.csv') for nm in names)
        ok = (n > 0 and len(g) == n and len(ids) == len(set(ids)) and all(ids)
              and all(float(p['power']) == 7 and p['pileType'] == 'AC' for p in g)
              and int(s['fast_count']) == 0 and int(s['slow_count']) == n
              and math.isfinite(float(s['latitude'])) and math.isfinite(float(s['longitude']))
              and has_raw)
        if ok: eligible.append(s)
        ac = [p for p in g if p['pileType'] == 'AC']
        dc = [p for p in g if p['pileType'] == 'DC']
        reasons=[]
        if not g or len(g) != n or len(ids) != len(set(ids)) or not all(ids): reasons.append('pile_inventory_missing_or_inconsistent')
        if not ac: reasons.append('no_AC_piles')
        if any(float(p['power']) != 7 for p in ac): reasons.append('AC_power_not_uniform_7kW')
        if len(ac) != int(s['slow_count']) or len(dc) != int(s['fast_count']) or len(ac)+len(dc)!=len(g): reasons.append('AC_slow_or_DC_fast_count_mismatch')
        if not has_raw: reasons.append('raw_series_not_in_archive_index')
        if not (math.isfinite(float(s['latitude'])) and math.isfinite(float(s['longitude']))): reasons.append('coordinates_missing')
        if not reasons: provider_eligible.append(s)
        provider_audit.append(dict(station_id=sid, charge_count=n, slow_count=int(s['slow_count']),fast_count=int(s['fast_count']),
            AC_7kw_piles=sum(float(p['power'])==7 for p in ac), registered_pile_rows=len(g),
            pure_7kw_ac_candidate=ok, compatible_AC_provider_static=not reasons,
            provider_exclusion_reason=';'.join(reasons), provider_capacity_field='slow_idle' if not reasons else '',
            time_series_validated=False))
    eligible.sort(key=lambda s: int(s['station_id']))
    assert len(eligible) == 1085, f'Unexpected static pool {len(eligible)}; check source version.'
    old = read_csv(meta/'pilot_stations.csv')
    old_ids = {int(s['station_id']) for s in old}
    byid = {int(s['station_id']): s for s in stations}
    compatible_ids = {int(s['station_id']) for s in eligible}
    provider_ids = {int(s['station_id']) for s in provider_eligible}
    write_csv(out/'provider_static_eligibility.csv', provider_audit)
    neighbor_rows = []
    summaries = []
    for sid in (1014, 1035):
        for radius in (1., 2., 3.):
            neighbors = [s for s in stations if int(s['station_id']) != sid and distance(byid[sid], s) <= radius]
            inside = [s for s in neighbors if int(s['station_id']) in old_ids]
            outside = [s for s in neighbors if int(s['station_id']) not in old_ids]
            comp_out = [s for s in outside if int(s['station_id']) in compatible_ids]
            prov_out = [s for s in outside if int(s['station_id']) in provider_ids]
            summaries.append(dict(station_id=sid, radius_km=radius, pilot_neighbors=len(inside),
                all_inventory_neighbors=len(neighbors), outside_pilot_neighbors=len(outside),
                outside_static_7kw_ac=len(comp_out), outside_static_7kw_ac_piles=sum(int(s['charge_count']) for s in comp_out),
                outside_static_7kw_ac_ids=','.join(s['station_id'] for s in comp_out),
                outside_compatible_AC_providers=len(prov_out),
                outside_compatible_AC_provider_ids=','.join(s['station_id'] for s in prov_out),
                outside_compatible_AC_piles=sum(int(s['slow_count']) for s in prov_out),
                dynamic_idle_validated=False))
            for s in neighbors:
                neighbor_rows.append(dict(station_id=sid, radius_km=radius, alternative_id=int(s['station_id']),
                    distance_km=distance(byid[sid], s), in_pilot=int(s['station_id']) in old_ids,
                    static_7kw_ac=int(s['station_id']) in compatible_ids,
                    static_AC_provider=int(s['station_id']) in provider_ids, charge_count=int(s['charge_count'])))
    write_csv(out/'p3_static_neighbor_summary.csv', summaries)
    write_csv(out/'p3_static_neighbors.csv', neighbor_rows)

    # Existing outputs only: decompose the already-seen gain by failed station.
    results = read_csv(root/'outputs/p3/results.csv')
    ties = read_csv(root/'outputs/p3/tie_sensitivity.csv')
    losses = read_csv(root/'outputs/p3/station_event_losses.csv')
    differences = []; attribution = []
    for rho in ('0.5', '1.0'):
        cond = lambda r: (r['station_scope']=='all_30' and float(r['radius_km'])==2 and float(r['capacity_share'])==float(rho) and r['start_regime']=='uniform')
        fine = next(r for r in results if cond(r) and r['method']=='five_min')
        refs = [(r['method'], r, False) for r in results if cond(r) and r['method'] in ('total_service','device_count')]
        refs += [(r['method']+'_training_total_tie', r, True) for r in ties if cond(r) and r['method'] in ('daily','hourly')]
        station_loss = {int(r['failed_station_id']): float(r['preventable_loss_sum_device_hours']) for r in losses if cond(r)}
        sf = set(map(int, fine['selected_station_ids'].split(',')))
        for name, ref, posthoc in refs:
            sr = set(map(int, ref['selected_station_ids'].split(',')))
            n = int(fine['scenario_count'])
            direct = float(fine['prevented_loss_scenario_sum_device_hours'])-float(ref['prevented_loss_scenario_sum_device_hours'])
            decomposition = sum(((sid in sf)-(sid in sr))*v for sid, v in station_loss.items())
            assert abs(direct-decomposition) < 1e-7
            differences.append(dict(capacity_share=float(rho), reference=name, reference_posthoc=posthoc,
                fine_selected=fine['selected_station_ids'], reference_selected=ref['selected_station_ids'],
                scenario_count=n, additional_scenario_sum_device_hours=direct,
                additional_device_hours_per_outage=direct/n,
                additional_device_minutes_per_outage=60*direct/n,
                improvement_percentage_point_difference=100*(float(fine['improvement_fraction'])-float(ref['improvement_fraction']))))
            for sid in sorted(sf | sr):
                attribution.append(dict(capacity_share=float(rho), reference=name, station_id=sid,
                    selected_fine=sid in sf, selected_reference=sid in sr,
                    signed_scenario_sum_device_hours=((sid in sf)-(sid in sr))*station_loss[sid],
                    signed_device_hours_per_outage=((sid in sf)-(sid in sr))*station_loss[sid]/n))
    write_csv(out/'p3_absolute_comparisons.csv', differences)
    write_csv(out/'p3_station_attribution.csv', attribution)

    # NEW candidate regions are metadata-only proposals, not selected by usage.
    # Every candidate is >6 km from all previous candidate stations. Greedy maximin
    # anchors give three geographically separated, dense local groups of 30.
    # Their 3 km capacity buffers cannot overlap previous/new candidate buffers.
    used = list(old); proposed=[]; region_stats=[]
    pool = list(eligible)
    for region in range(1, 4):
        permitted = [s for s in pool if min(distance(s,u) for u in used) > 6.]
        options=[]
        for anchor in permitted:
            group = sorted(permitted, key=lambda s:(distance(anchor,s), int(s['station_id'])))[:30]
            if len(group)==30 and distance(anchor, group[-1]) <= 3.:
                options.append((min(distance(anchor,u) for u in used), int(anchor['station_id']), anchor, group))
        if not options: break
        _, _, anchor, group = sorted(options, key=lambda o:(-o[0],o[1]))[0]
        buffers = [s for s in provider_eligible if min(distance(s, c) for c in group) <= 3.]
        region_stats.append(dict(region=f'R{region}', anchor_station_id=int(anchor['station_id']), candidate_count=30,
            max_anchor_distance_km=max(distance(anchor,s) for s in group),
            candidate_piles=sum(int(s['charge_count']) for s in group), static_provider_pool_3km=len(buffers),
            min_distance_to_previous_candidates_km=min(distance(c,u) for c in group for u in used),
            time_series_examined=False, status='metadata_only_proposal_not_final'))
        for s in group:
            proposed.append(dict(region=f'R{region}', station_id=int(s['station_id']), latitude=s['latitude'],
                longitude=s['longitude'], charge_count=int(s['charge_count']), distance_to_anchor_km=distance(anchor,s)))
        used.extend(group)
    write_csv(out/'p4_candidate_regions_metadata_only.csv', proposed)
    write_csv(out/'p4_region_summary_metadata_only.csv', region_stats)

    after = {p: sha(args.repo / p) for p in before}
    assert before == after, 'Source files changed during read-only audit.'
    (out/'source_hashes.json').write_text(json.dumps(before, ensure_ascii=False, indent=2), encoding='utf-8')
    summary = dict(audit_date=datetime.now(timezone.utc).date().isoformat(), audited_worktree_commit=commit,
        known_successful_p3_commit='9fcb05fd649234d5d0014ea357defdc27781cc4d',
        original_scientific_files_unchanged=True, scientific_files_hashed=len(before),
        tracked_scientific_files_hashed=len(before) if enumeration == 'git_tracked_files' else None,
        source_file_enumeration=enumeration,
        input_time_series_parsed=False, existing_raw_bytes_read_for_checksum=True,
        new_time_series_downloaded_or_parsed=False, p4_p5_experiments_run=False,
        static_inventory_stations=len(stations), static_eligible_7kw_ac=len(eligible),
        static_compatible_AC_provider_count=len(provider_eligible),
        new_region_proposal_count=len(region_stats), coordinate_interpretation='GCJ-02 per author GitHub; Dryad README conflicts (WGS-84); not resolved',
        dynamic_capacity_of_extra_stations_verified=False)
    (out/'audit_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(dict(summary=summary,neighbor_summary=summaries,comparisons=differences,region_proposals=region_stats),ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
