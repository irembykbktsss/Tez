"""P1: transparent station/day quality audit. No imputation; no outage simulation."""
from pathlib import Path
import json, hashlib
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
START=pd.Timestamp('2022-12-10'); SPLIT=pd.Timestamp('2022-12-24'); END=pd.Timestamp('2023-01-07')
DELTA=5/60
CORE=['busy','idle','fast_busy','fast_idle','slow_busy','slow_idle','duration','volume']
COUNTS=CORE[:6]

def audit_frame(frame, station_id, count):
    frame=frame.copy()
    frame['time']=pd.to_datetime(frame['time'],errors='coerce')
    frame=frame.loc[(frame.time>=START)&(frame.time<END)].copy()
    for col in CORE: frame[col]=pd.to_numeric(frame[col],errors='coerce')
    flags=pd.DataFrame(index=frame.index)
    flags['yinelenen_zaman']=frame.time.duplicated(keep=False)
    flags['bes_dakika_izgarasi_disinda']=(frame.time.dt.second!=0)|(frame.time.dt.microsecond!=0)|(frame.time.dt.minute%5!=0)
    flags['temel_alanda_eksik_veya_sonsuz']=~np.isfinite(frame[CORE]).all(axis=1)
    flags['cihaz_sayisi_negatif_veya_kesirli']=(frame[COUNTS]<0).any(axis=1)|((frame[COUNTS]-frame[COUNTS].round()).abs()>1e-8).any(axis=1)
    flags['busy_idle_envanter_uyusmazligi']=(frame.busy+frame.idle-count).abs()>1e-8
    flags['cihaz_turu_alt_toplam_uyusmazligi']=((frame.fast_busy+frame.slow_busy-frame.busy).abs()>1e-8)|((frame.fast_idle+frame.slow_idle-frame.idle).abs()>1e-8)|(frame.fast_busy!=0)|(frame.fast_idle!=0)
    flags['sure_fiziksel_kapasite_disinda']=(frame.duration<0)|(frame.duration>count*DELTA+1e-8)
    flags['enerji_sure_7kW_uyusmazligi']=(frame.volume<0)|~np.isclose(frame.volume,7*frame.duration,rtol=1e-8,atol=1e-8)
    flags['sure_bes_dakikalik_cihaz_birimi_degil']=((frame.duration/DELTA)-(frame.duration/DELTA).round()).abs()>1e-6
    # For the proposed concurrent-transfer model, own service plus idle capacity
    # must fit within the physical device-time budget. No clipping is applied.
    flags['hizmet_ve_bos_kapasite_ayni_araliga_sigmiyor']=frame.duration+frame.idle*DELTA>count*DELTA+1e-8
    # Missing values are their own cause, not evidence of a second mismatch.
    missing_core=flags['temel_alanda_eksik_veya_sonsuz']
    flags.loc[missing_core,flags.columns.difference(['yinelenen_zaman','bes_dakika_izgarasi_disinda','temel_alanda_eksik_veya_sonsuz'])]=False
    frame['valid']=~flags.any(axis=1)
    bad=[]
    for ix in flags.index[flags.any(axis=1)]:
        bad.append({'station_id':station_id,'time':frame.loc[ix,'time'].isoformat(),'reason':';'.join(flags.columns[flags.loc[ix]])})
    expected=pd.date_range(START,END,freq='5min',inclusive='left')
    missing=expected.difference(frame.time)
    bad.extend({'station_id':station_id,'time':t.isoformat(),'reason':'kayit_yok'} for t in missing)
    days=[]
    for day in pd.date_range(START,END,freq='D',inclusive='left'):
        f=frame[(frame.time>=day)&(frame.time<day+pd.Timedelta(days=1))]
        m=missing[(missing>=day)&(missing<day+pd.Timedelta(days=1))]
        reasons=[]
        if len(m): reasons.append(f'kayit_yok:{len(m)}')
        for name in flags:
            n=int(flags.loc[f.index,name].sum())
            if n: reasons.append(f'{name}:{n}')
        valid=(not reasons) and len(f)==288
        days.append({'station_id':station_id,'date':day.strftime('%Y-%m-%d'),'period':'egitim' if day<SPLIT else 'ayrilmis_test','expected_rows':288,'observed_rows':len(f),'missing_slots':len(m),'invalid_rows':int((~f.valid).sum()),'day_valid':valid,'exclusion_reason':';'.join(reasons),'duration_device_hours':float(f.duration.sum()) if valid else None,'available_device_hours':float(f.idle.sum()*DELTA) if valid else None,'energy_proxy_kwh':float(f.volume.sum()) if valid else None})
    valid_values=frame.loc[frame.valid]
    summary={'station_id':station_id,'charge_count':count,'expected_rows':len(expected),'observed_rows':len(frame),'missing_slots':len(missing),'invalid_rows':int((~frame.valid).sum()),'valid_days':sum(d['day_valid'] for d in days),'valid_train_days':sum(d['day_valid'] and d['period']=='egitim' for d in days),'valid_test_days':sum(d['day_valid'] and d['period']=='ayrilmis_test' for d in days),'busy_positive_duration_zero_rows':int(((frame.busy>0)&(frame.duration==0)).sum()),'positive_duration_rows':int((frame.duration>0).sum()),'max_duration_device_hours':float(frame.duration.max()),'max_duration_capacity_share':float(frame.duration.max()/(count*DELTA)),'zero_service_all_valid_rows':bool((valid_values.duration==0).all())}
    summary.update({name+'_rows':int(flags[name].sum()) for name in flags})
    summary.update({name+'_missing_cells':int(frame[name].isna().sum()) for name in CORE})
    summary['recorded_service_sum_all_finite_rows']=float(frame.duration.sum(min_count=1))
    summary['recorded_energy_proxy_sum_all_finite_rows']=float(frame.volume.sum(min_count=1))
    summary['recorded_service_sum_is_complete']=not bool(frame.duration.isna().any())
    return frame,summary,days,bad

def main():
    out=ROOT/'outputs';out.mkdir(exist_ok=True)
    stations=pd.read_csv(ROOT/'data/metadata/pilot_stations.csv')
    summaries=[];days=[];bad=[];frames={}
    for row in stations.to_dict('records'):
        sid=int(row['station_id']);f=pd.read_csv(ROOT/f'data/raw/{sid}.csv')
        frames[sid],summary,d,b=audit_frame(f,sid,int(row['charge_count']))
        summaries.append(summary);days.extend(d);bad.extend(b)
    ss=pd.DataFrame(summaries).sort_values('station_id');dd=pd.DataFrame(days)
    # Station inclusion depends only on the predeclared training window.
    ss['included_training_model']=ss.valid_train_days>=10
    ss['station_decision_reason']=np.where(ss.included_training_model,'egitimde_en_az_10_tam_gun','egitimde_10_tam_gunden_az')
    ids=ss.loc[ss.included_training_model,'station_id'].tolist()
    date_audit=[]
    for day,g in dd.groupby('date',sort=True):
        included=g[g.station_id.isin(ids)]
        invalid=included.loc[~included.day_valid,'station_id'].astype(str).tolist()
        date_audit.append({'date':day,'period':g.period.iloc[0],'stations_in_model':len(ids),'valid_station_count':int(included.day_valid.sum()),'include_common_panel':len(ids)>0 and not invalid,'excluded_due_to_stations':','.join(invalid),'reason':'tum_model_istasyonlarinda_tam_ve_gecerli' if not invalid else 'en_az_bir_istasyonda_eksik_veya_gecersiz_kayit'})
    date_audit=pd.DataFrame(date_audit)
    dd=dd.merge(date_audit[['date','include_common_panel']],on='date',how='left')
    observations=[]
    for sid,f in frames.items():
        valid=f.loc[f.valid]
        if len(valid) and valid.duration.eq(0).all():
            observations.append({'station_id':sid,'valid_rows':len(valid),'duration_zero_rows':int(valid.duration.eq(0).sum()),'busy_positive_duration_zero_rows':int(((valid.busy>0)&valid.duration.eq(0)).sum()),'busy_values':','.join(str(int(v)) for v in sorted(valid.busy.unique())),'idle_values':','.join(str(int(v)) for v in sorted(valid.idle.unique())),'interpretation':'Kayitli sure tum donemde sifir. Gercek talep yoklugu veya calisir cihaz kaniti degildir; kullanim azligi nedeniyle dislanmadi.'})
    pd.DataFrame(observations,columns=['station_id','valid_rows','duration_zero_rows','busy_positive_duration_zero_rows','busy_values','idle_values','interpretation']).to_csv(out/'observation_flags.csv',index=False)
    ss.to_csv(out/'station_quality.csv',index=False)
    dd.to_csv(out/'station_day_audit.csv',index=False)
    date_audit.to_csv(out/'date_inclusion_audit.csv',index=False)
    pd.DataFrame(bad,columns=['station_id','time','reason']).to_csv(out/'row_exclusions.csv',index=False)
    train_dates=date_audit.loc[(date_audit.period=='egitim')&date_audit.include_common_panel,'date'].tolist()
    test_dates=date_audit.loc[(date_audit.period=='ayrilmis_test')&date_audit.include_common_panel,'date'].tolist()
    panel=[]
    for sid in ids:
        f=frames[sid].copy();f['date']=f.time.dt.strftime('%Y-%m-%d')
        f=f[f.valid&f.date.isin(train_dates)]
        f.insert(0,'station_id',sid);panel.append(f)
    panel=pd.concat(panel,ignore_index=True) if panel else pd.DataFrame()
    panel.to_csv(out/'training_panel.csv',index=False)
    summary={'sample_stations':len(ss),'training_eligible_stations':len(ids),'included_station_ids':ids,'excluded_station_ids':ss.loc[~ss.included_training_model,'station_id'].tolist(),'audited_days':28,'expected_rows':int(ss.expected_rows.sum()),'observed_rows':int(ss.observed_rows.sum()),'missing_slots':int(ss.missing_slots.sum()),'invalid_rows':int(ss.invalid_rows.sum()),'station_days':len(dd),'valid_station_days':int(dd.day_valid.sum()),'common_train_dates':train_dates,'reserved_common_test_dates':test_dates,'common_train_days':len(train_dates),'reserved_common_test_days':len(test_dates),'training_panel_rows':len(panel),'training_total_device_hours':float(panel.duration.sum()) if len(panel) else None,'all_sample_observed_zero_duration_fraction':float(sum((f.duration==0).sum() for f in frames.values())/sum(len(f) for f in frames.values())),'inclusion_threshold_training_days':10,'no_imputation':True,'test_values_used_for_selection':False,'outage_experiments_run':False,'gate_pass':len(ids)>=20 and len(train_dates)>=7 and len(test_dates)>=7,'gate_definition':'At least 20 training-eligible stations and 7 common complete days in each predeclared period; test validity is a feasibility gate only, not a station selector.'}
    (out/'p1_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
    print(json.dumps(summary,indent=2,ensure_ascii=False))

if __name__=='__main__':main()
