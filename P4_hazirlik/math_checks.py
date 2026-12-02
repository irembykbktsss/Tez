"""Exact, synthetic mathematical controls only. No UrbanEV/P4 experiment.
Usage: python math_checks.py --out evidence_reproduced/math_checks.json
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import argparse
import json


def phi(x):
    return max(F(0), x)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    package=Path(__file__).resolve().parent
    ap.add_argument('--out',type=Path,default=package/'evidence_reproduced/math_checks.json')
    args=ap.parse_args()
    if args.out.resolve().is_relative_to(package/'evidence'):
        ap.error('Referans evidence dosyalari korunur. evidence_reproduced gibi ayri bir cikti secin.')
    count=0; equalities=0; strict=0
    for z in product(range(-2,3),repeat=3):
        for weights in product(range(3),repeat=3):
            if sum(weights)==0: continue
            a=[F(w,sum(weights)) for w in weights]
            mu=sum(ai*zi for ai,zi in zip(a,z))
            fine=sum(ai*phi(zi) for ai,zi in zip(a,z))
            gap=fine-phi(mu)
            positive=sum(ai*phi(zi) for ai,zi in zip(a,z))
            negative=sum(ai*phi(-zi) for ai,zi in zip(a,z))
            support=[zi for ai,zi in zip(a,z) if ai>0]
            mixed=min(support)<0<max(support)
            assert gap==min(positive,negative)
            assert gap==(sum(ai*abs(zi) for ai,zi in zip(a,z))-abs(mu))/2
            assert gap>=0 and ((gap==0)==(not mixed))
            count+=1; equalities+=int(gap==0); strict+=int(gap>0)
    # Uniform temporal aggregation with DIFFERENT event weights can overestimate.
    z=[F(-1),F(3)]; w=[F(9),F(1)]; total=sum(w)
    fine=sum(wi*phi(zi) for wi,zi in zip(w,z))
    mu_u=sum(z)/len(z); mu_w=sum(wi*zi for wi,zi in zip(w,z))/total
    gap=fine-total*phi(mu_u)
    jensen=fine-total*phi(mu_w)
    mismatch=total*(phi(mu_w)-phi(mu_u))
    assert gap==jensen+mismatch==F(-7)
    # A higher training score is not a guarantee about the subsequent period.
    train={'A':[F(1),F(1)],'B':[F(-4),F(4)]}
    test={'A':[F(3),F(3)],'B':[F(0),F(0)]}
    fine_score={k:sum(map(phi,v))/2 for k,v in train.items()}
    coarse_score={k:phi(sum(v)/2) for k,v in train.items()}
    fine_pick=max(fine_score,key=fine_score.get); coarse_pick=max(coarse_score,key=coarse_score.get)
    assert fine_pick=='B' and coarse_pick=='A'
    assert sum(map(phi,test[fine_pick]))/2==0
    assert sum(map(phi,test[coarse_pick]))/2==3
    # Periodic diagnostic only: all 288 possible starts cover each bin 18 times.
    counts=[0]*288
    for start in range(288):
        for lag in range(6,24): counts[(start+lag)%288]+=1
    assert set(counts)=={18}
    result=dict(p4_p5_experiments_run=False,synthetic_only=True,exact_jensen_cases=count,
        equality_cases=equalities,strict_cases=strict,all_exact_checks_pass=True,
        mismatched_weight_example=dict(z=[-1,3],weights=[9,1],fine_weighted_loss=int(fine),
            uniform_aggregate_weighted_loss=int(total*phi(mu_u)),fine_minus_coarse=int(gap),
            matched_jensen_term=int(jensen),weight_mismatch_term=int(mismatch)),
        decision_counterexample=dict(fine_train_choice=fine_pick,coarse_train_choice=coarse_pick,
            fine_future_service=0,coarse_future_service=3,units='abstract normalized example, not UrbanEV'),
        periodic_coverage_each_bin=18)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__': main()
