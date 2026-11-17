"""Real-data aggregation invariance check and small labelled mathematical examples."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from model import represent, priority_score, stable_top_k

ROOT=Path(__file__).resolve().parents[1]

def main():
    out=ROOT/'outputs'
    panel=pd.read_csv(out/'training_panel.csv',parse_dates=['time'])
    if panel.time.min()<pd.Timestamp('2022-12-10') or panel.time.max()>=pd.Timestamp('2022-12-24'):raise AssertionError('Training-period boundary or test leakage')
    rows=[]
    for sid,g in panel.groupby('station_id',sort=True):
        g=g.sort_values('time');x=g.duration.to_numpy()
        if len(x)%288:raise AssertionError('Incomplete training days')
        raw=float(x.sum());h=float(g.groupby(g.time.dt.floor('h')).duration.sum().sum());d=float(g.groupby(g.time.dt.floor('D')).duration.sum().sum())
        ticks=np.rint(x*12).astype(np.int64)
        if not np.allclose(ticks,x*12,rtol=0,atol=1e-6):raise AssertionError('Noninteger 5-minute device units')
        t5=int(ticks.sum());t60=int(ticks.reshape(-1,12).sum(axis=1).sum());t1440=int(ticks.reshape(-1,288).sum(axis=1).sum())
        assert t5==t60==t1440
        rows.append({'station_id':int(sid),'raw_5min_device_hours':raw,'hourly_sum_device_hours':h,'daily_sum_device_hours':d,'max_float_difference_hours':max(abs(raw-h),abs(raw-d)),'five_minute_device_units':t5,'hourly_device_units':t60,'daily_device_units':t1440,'exact_equality':True,'observations':len(x)})
    result=pd.DataFrame(rows)
    for col,label in [('raw_5min_device_hours','rank_5min'),('hourly_sum_device_hours','rank_hourly'),('daily_sum_device_hours','rank_daily')]:
        order=stable_top_k(result[col].tolist(),result.station_id.tolist(),len(result));mp={sid:i+1 for i,sid in enumerate(order)}
        result[label]=result.station_id.map(mp)
    assert result.rank_5min.equals(result.rank_hourly) and result.rank_5min.equals(result.rank_daily)
    result.to_csv(out/'aggregation_control.csv',index=False)
    # Illustrative two-station case. All other bins are zero, same total use.
    a=np.zeros(288);b=np.zeros(288);a[:6]=1/12;b[6:12]=1/12
    toy=[]
    for r in [1440,60,5]:
        for sid,x in [('A',a),('B',b)]:
            z=represent(x,r)
            toy.append({'synthetic_station':sid,'resolution_minutes':r,'total_device_hours':float(z.sum()),'normal_repair_minutes':120,'fast_repair_minutes':30,'outage_start':'00:00','saved_device_hours':priority_score(z,np.zeros((0,288)),[0])})
    pd.DataFrame(toy).to_csv(out/'synthetic_timing_example.csv',index=False)
    summary={'stations_tested':len(result),'training_days_per_station':int(result.observations.iloc[0]//288),'common_training_end':panel.time.max().isoformat(),'identical_full_ranking':True,'exact_integer_unit_sums_equal':True,'max_float_difference_hours':float(result.max_float_difference_hours.max()),'total_training_service_device_hours':float(result.raw_5min_device_hours.sum()),'top3_total_use_control':stable_top_k(result.raw_5min_device_hours,result.station_id,3),'p3_p4_real_data_experiments_run':False,'synthetic_examples_are_empirical_results':False}
    (out/'p2_control_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
    print(json.dumps(summary,indent=2,ensure_ascii=False))

if __name__=='__main__':main()
