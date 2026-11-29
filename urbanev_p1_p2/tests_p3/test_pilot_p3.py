import json
import sys
import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from pilot_p3 import (adjacency, coverage_weights, distance_matrix, event_losses,
    make_training_selections, negative_controls, paired_block_comparisons,
    read_period, residual_service, start_indices, tie_sensitivity_cases)
from model import represent, single_outage_loss


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.config=json.loads((Path(__file__).resolve().parents[1]/'config/p3_pilot.json').read_text())
        self.index=pd.date_range('2022-12-10',periods=576,freq='5min')

    def test_vectorized_event_losses_match_independent_scalar_model(self):
        rng=np.random.default_rng(719)
        x=rng.integers(0,10,(3,576))/12
        a=rng.integers(0,5,(3,576))/12
        neighbors=np.array([[False,True,True],[True,False,False],[True,False,False]])
        starts=np.array([0,6,267,280,288,552])
        residual=residual_service(x,a,neighbors,.5)
        normal,gain=event_losses(residual,starts)
        for i in range(3):
            for j,s in enumerate(starts):
                direct=single_outage_loss(x[i],a[neighbors[i]],int(s),120,.5)
                fast=single_outage_loss(x[i],a[neighbors[i]],int(s),30,.5)
                self.assertAlmostEqual(normal[i,j],direct,places=10)
                self.assertAlmostEqual(gain[i,j],direct-fast,places=10)

    def test_cross_midnight_allowed_but_period_end_not_wrapped(self):
        starts=start_indices(self.index,120)
        self.assertIn(280,starts)
        self.assertEqual(starts[-1],552)
        self.assertEqual(len(starts),553)
        with self.assertRaises(ValueError):event_losses(np.zeros((1,576)),[553])

    def test_predeclared_start_bands_have_exact_counts(self):
        starts=start_indices(self.index,120,[480,600])
        self.assertEqual(len(starts),48)
        self.assertTrue(all(t.hour in (8,9) for t in self.index[starts]))
        self.assertFalse(any(t.hour==10 for t in self.index[starts]))

    def test_capacity_is_concurrent_and_cannot_exceed_service_or_idle(self):
        x=np.zeros((2,288));a=x.copy();x[0,6]=2/12;a[1,7]=4/12
        graph=np.array([[False,True],[True,False]])
        self.assertAlmostEqual(residual_service(x,a,graph,1)[0,6],2/12)
        a[1,6]=1/12
        self.assertAlmostEqual(residual_service(x,a,graph,.5)[0,6],1.5/12)
        a[1,6]=100/12
        self.assertEqual(residual_service(x,a,graph,1)[0,6],0)

    def test_failed_station_not_its_own_alternative(self):
        with self.assertRaises(ValueError):
            residual_service(np.ones((1,288)),np.ones((1,288)),np.ones((1,1),bool),1)

    def test_no_transfer_has_no_geographic_effect(self):
        x=np.arange(576).reshape(2,288)/1000;a=np.ones_like(x)
        zero=np.zeros((2,2),bool);full=~np.eye(2,dtype=bool)
        np.testing.assert_array_equal(residual_service(x,a,zero,0),residual_service(x,a,full,0))

    def test_no_missing_to_zero_or_silent_duplicate_grid(self):
        stations=pd.DataFrame({'station_id':[1],'charge_count':[1]})
        index=pd.date_range('2022-12-10',periods=288,freq='5min')
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'data/raw').mkdir(parents=True)
            frame=pd.DataFrame({'time':index,'duration':np.zeros(288),'idle':np.ones(288)})
            frame.to_csv(root/'data/raw/1.csv',index=False)
            _,x,_=read_period(stations,'2022-12-10','2022-12-11',root)
            self.assertEqual(x.sum(),0)
            frame.loc[7,'duration']=np.nan
            frame.to_csv(root/'data/raw/1.csv',index=False)
            with self.assertRaises(ValueError):read_period(stations,'2022-12-10','2022-12-11',root)
            frame.loc[7,'duration']=0;frame.loc[8,'time']=frame.loc[7,'time']
            frame.to_csv(root/'data/raw/1.csv',index=False)
            with self.assertRaises(ValueError):read_period(stations,'2022-12-10','2022-12-11',root)

    def test_half_hour_loss_remains_after_fast_repair(self):
        normal,gain=event_losses(np.ones((1,288))/12,[0])
        self.assertAlmostEqual(normal[0,0],2)
        self.assertAlmostEqual(gain[0,0],1.5)
        self.assertAlmostEqual(normal[0,0]-gain[0,0],.5)

    def test_coverage_formula_accounts_for_finite_boundary_effect(self):
        x=np.zeros((1,576));x[0,0]=1;x[0,-1]=2
        starts=start_indices(self.index,120)
        weights=coverage_weights(576,starts)
        direct=[]
        for r in [5,60,1440]:
            z=represent(x,r)
            score=event_losses(z,starts)[1].mean()
            self.assertAlmostEqual(score,float((z@weights).item()/len(starts)),places=12)
            direct.append(score)
        self.assertGreater(max(direct)-min(direct),1e-4)

    def test_periodic_negative_control_preserves_equal_scores(self):
        stations=pd.DataFrame({'station_id':[1,2,3]})
        x=np.random.default_rng(19).integers(0,6,(3,576))/12
        _,_,summary=negative_controls(stations,self.index,x,self.config)
        self.assertTrue(summary['periodic_no_transfer_equal_scores_pass'])
        self.assertTrue(summary['periodic_no_transfer_identical_full_ranking'])
        self.assertTrue(summary['finite_boundary_decomposition_pass'])

    def test_geometric_neighbors_are_symmetric_and_exclude_self(self):
        stations=pd.DataFrame({'latitude':[0,0,0],'longitude':[0,.01,.03]})
        dist=distance_matrix(stations)
        self.assertAlmostEqual(dist[0,1],1.1119508,places=6)
        graph=adjacency(dist,2)
        np.testing.assert_array_equal(graph,graph.T)
        self.assertFalse(np.diag(graph).any())
        self.assertTrue(graph[0,1]);self.assertFalse(graph[0,2])

    def test_fixed_seed_and_training_selection_are_reproducible(self):
        stations=pd.DataFrame({'station_id':[1,2,3,4],'charge_count':[4,4,4,4],
            'latitude':[22.7]*4,'longitude':[113.7,113.71,113.72,113.73]})
        x=np.random.default_rng(5).integers(0,3,(4,576))/12;a=np.zeros_like(x)
        cfg={**self.config,'station_scopes':{'all_4':[]},'radii_km':[2.],'capacity_shares':[0.],
             'start_regimes':{'uniform':None}}
        cases,_,_,perm=make_training_selections(stations,self.index,x,a,cfg)
        # No test array is an argument to this selection API.
        again,_,_,perm2=make_training_selections(stations,self.index,x.copy(),a.copy(),cfg)
        self.assertEqual(cases,again);self.assertEqual(perm,perm2)
        self.assertEqual(len(cases[0]['selections']['fixed_random']),3)

    def test_bootstrap_uses_seven_paired_two_day_blocks(self):
        records=[]
        for day in pd.date_range('2022-12-24',periods=14):
            for m in ['five_min','daily','hourly','total_service','device_count','fixed_random']:
                records.append({'case_id':'x','station_scope':'all_30','station_count':30,'radius_km':2.,
                    'capacity_share':1.,'start_regime':'uniform','method':m,'date':day.strftime('%Y-%m-%d'),
                    'scenario_count':100,'unprioritized_loss_device_hours':20.,
                    'prevented_loss_device_hours':5. if m=='five_min' else 4.})
        result=paired_block_comparisons(pd.DataFrame(records),self.config)
        self.assertTrue((result.blocks==7).all());self.assertTrue((result.block_days==2).all())
        np.testing.assert_allclose(result.difference_expected_device_hours_per_outage,.01)
        np.testing.assert_allclose(result.improvement_difference_percentage_points,5.)
        self.assertTrue((result.ci95_lower_device_hours_per_outage<=.01+1e-12).all())
        self.assertTrue((result.ci95_upper_device_hours_per_outage>=.01-1e-12).all())

    def test_training_total_tiebreak_preserves_positive_score_priority(self):
        case={'case_id':'x','station_scope':'all_4','station_count':4,'radius_km':2.,
              'capacity_share':1.,'start_regime':'uniform',
              'selections':{m:[2,1,3] for m in ['daily','hourly','five_min']}}
        rows=[]
        for m in ['daily','hourly','five_min']:
            for sid,v in [(1,0),(2,2),(3,0),(4,0)]:
                rows.append({'case_id':'x','method':m,'station_id':sid,'selection_score':v})
        for sid,v in [(1,0),(2,1),(3,100),(4,50)]:
            rows.append({'case_id':'x','method':'total_service','station_id':sid,'selection_score':v})
        result,audit=tie_sensitivity_cases([case],pd.DataFrame(rows))
        self.assertEqual(result[0]['selections']['daily'],[2,3,4])
        self.assertEqual(case['selections']['daily'],[2,1,3])
        self.assertTrue((audit.test_values_used_for_tiebreak==False).all())


if __name__=='__main__':unittest.main(verbosity=2)
