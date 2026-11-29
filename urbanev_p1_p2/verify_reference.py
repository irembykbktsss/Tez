"""Compare regenerated numeric outputs with the delivered pilot reference.

Environment, runtime and git-state evidence are intentionally not byte-equal
targets. CSV numbers use a declared tolerance; IDs, flags, labels and order
are exact. This script never overwrites reference results.
"""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
stage=sys.argv[1] if len(sys.argv)>1 else 'p3'
if stage not in ('p1p2','p3'):raise SystemExit('Use p1p2 or p3')
reference=ROOT/'reference'/stage
actual=ROOT/'outputs'/('p3' if stage=='p3' else '')
checks=[]
def compare_json(a,b,location):
    if isinstance(a,dict):
        if not isinstance(b,dict) or a.keys()!=b.keys():raise AssertionError(f'JSON keys differ: {location}')
        for k in a:compare_json(a[k],b[k],location+'.'+k)
    elif isinstance(a,list):
        if not isinstance(b,list) or len(a)!=len(b):raise AssertionError(f'JSON list differs: {location}')
        for i,(av,bv) in enumerate(zip(a,b)):compare_json(av,bv,location+f'[{i}]')
    elif isinstance(a,float):
        if not isinstance(b,(int,float)) or not np.isclose(a,b,rtol=1e-10,atol=1e-9):raise AssertionError(f'JSON number differs: {location}')
    elif type(a)!=type(b) or a!=b:raise AssertionError(f'JSON value differs: {location}')
for source in sorted(reference.glob('*.csv')):
    target=actual/source.name
    if not target.exists():raise AssertionError(f'Missing regenerated output: {target.name}')
    a=pd.read_csv(source);b=pd.read_csv(target)
    if list(a.columns)!=list(b.columns) or a.shape!=b.shape:raise AssertionError(f'Schema/shape differs: {source.name}')
    for col in a:
        if pd.api.types.is_numeric_dtype(a[col]) and not pd.api.types.is_bool_dtype(a[col]):
            if pd.api.types.is_integer_dtype(a[col]) and pd.api.types.is_integer_dtype(b[col]):
                ok=np.array_equal(a[col],b[col])
            else:ok=np.allclose(a[col].to_numpy(float),b[col].to_numpy(float),rtol=1e-10,atol=1e-9,equal_nan=True)
        else:ok=a[col].equals(b[col])
        if not ok:raise AssertionError(f'Reference mismatch: {source.name}, {col}')
    checks.append({'file':source.name,'rows':len(a),'status':'matched'})
for source in sorted(reference.glob('*.json')):
    compare_json(json.loads(source.read_text(encoding='utf-8')),json.loads((actual/source.name).read_text(encoding='utf-8')),source.name)
    checks.append({'file':source.name,'status':'matched_json'})
if not checks:raise AssertionError('Reference set is empty')
result={'stage':stage,'matched_files':len(checks),'numeric_rtol':1e-10,'numeric_atol':1e-9,'checks':checks}
(actual/'reference_check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
