import sys,unittest
from pathlib import Path
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from validate_p1 import audit_frame

class QualityTests(unittest.TestCase):
    def sample(self):
        return pd.DataFrame({'time':pd.date_range('2022-12-10',periods=288,freq='5min'),'busy':1,'idle':1,'fast_busy':0,'fast_idle':0,'slow_busy':1,'slow_idle':1,'duration':1/12,'volume':7/12})
    def test_missing_cell_is_not_valid_zero(self):
        f=self.sample();f.loc[5,'duration']=np.nan
        audited,s,days,issues=audit_frame(f,1,2)
        self.assertTrue(pd.isna(audited.loc[5,'duration']))
        self.assertFalse(days[0]['day_valid']);self.assertIsNone(days[0]['duration_device_hours'])
        self.assertEqual(s['temel_alanda_eksik_veya_sonsuz_rows'],1)
        self.assertEqual(s['enerji_sure_7kW_uyusmazligi_rows'],0)
    def test_missing_timestamp_is_distinct_from_missing_cell(self):
        f=self.sample().drop(index=5)
        _,s,days,issues=audit_frame(f,1,2)
        self.assertEqual(days[0]['missing_slots'],1);self.assertFalse(days[0]['day_valid'])
        self.assertEqual(s['temel_alanda_eksik_veya_sonsuz_rows'],0)
    def test_real_zero_remains_valid(self):
        f=self.sample();f.loc[:,'duration']=0;f.loc[:,'volume']=0
        _,s,days,issues=audit_frame(f,1,2)
        self.assertTrue(days[0]['day_valid']);self.assertEqual(days[0]['duration_device_hours'],0)

if __name__=='__main__':unittest.main(verbosity=2)
