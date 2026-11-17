import sys, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from model import represent, single_outage_loss, priority_score, stable_top_k

class ModelTests(unittest.TestCase):
    def test_additive_totals_and_ranks_are_preserved(self):
        x=np.random.default_rng(1611).integers(0,20,(4,288))/12
        for r in [5,60,1440]:
            np.testing.assert_allclose(represent(x,r).sum(axis=1),x.sum(axis=1))
            self.assertEqual(stable_top_k(represent(x,r).sum(axis=1),[1,2,3,4],3),stable_top_k(x.sum(axis=1),[1,2,3,4],3))
    def test_missing_is_not_zero(self):
        x=np.zeros(288);x[8]=np.nan
        with self.assertRaises(ValueError):represent(x,60)
    def test_incomplete_day_rejected(self):
        with self.assertRaises(ValueError):represent(np.zeros(287),60)
    def test_30_minute_repair_still_loses_service(self):
        x=np.ones(288)/12;c=np.zeros((0,288))
        self.assertAlmostEqual(single_outage_loss(x,c,0,30),0.5)
        self.assertAlmostEqual(single_outage_loss(x,c,0,120),2)
        self.assertAlmostEqual(priority_score(x,c,[0]),1.5)
    def test_constant_profiles_give_equal_scores(self):
        x=np.ones(288)/12;c=np.ones((1,288))/48
        scores=[priority_score(represent(x,r),represent(c,r),[0,12,36]) for r in [5,60,1440]]
        np.testing.assert_allclose(scores,scores[0])
    def test_capacity_never_exceeds_available(self):
        x=np.ones(288)/12;c=np.ones((1,288))/24
        self.assertAlmostEqual(single_outage_loss(x,c,0,120),1)
        self.assertAlmostEqual(single_outage_loss(x,c*4,0,120),0)
    def test_temporal_capacity_aggregation_can_hide_shortfall(self):
        x=np.zeros(288);c=np.zeros((1,288));x[6]=1/12;c[0,7]=1/12
        fine=priority_score(x,c,[0]);coarse=priority_score(represent(x,60),represent(c,60),[0])
        self.assertAlmostEqual(fine,1/12);self.assertAlmostEqual(coarse,0)
    def test_time_localized_use_can_change_order(self):
        a=np.zeros(288);b=np.zeros(288);a[:6]=1/12;b[6:12]=1/12;c=np.zeros((0,288))
        self.assertAlmostEqual(priority_score(a,c,[0]),0)
        self.assertAlmostEqual(priority_score(b,c,[0]),0.5)
        self.assertAlmostEqual(priority_score(represent(a,60),c,[0]),priority_score(represent(b,60),c,[0]))
    def test_uniform_periodic_start_linear_case_is_invariant(self):
        # Periodic toy only; no real observations are wrapped in P1 or P2.
        x=np.random.default_rng(16).integers(0,10,288)/12
        scores=[]
        for r in [5,60,1440]:
            z=np.tile(represent(x,r),2)
            scores.append(priority_score(z,np.zeros((0,576)),list(range(288))))
        np.testing.assert_allclose(scores,18*x.sum()/288)
    def test_deterministic_ties(self):
        self.assertEqual(stable_top_k([1,1,1],[4,2,3],2),[2,3])
    def test_window_outside_data_rejected(self):
        with self.assertRaises(ValueError):single_outage_loss(np.zeros(288),np.zeros((0,288)),280,120)

if __name__=='__main__':unittest.main(verbosity=2)
