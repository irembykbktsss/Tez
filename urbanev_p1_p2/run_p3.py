"""Run the limited P3 pilot and its independent control tests."""
from pathlib import Path
import os
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
out=ROOT/'outputs/p3'
out.mkdir(parents=True,exist_ok=True)
env={**os.environ,'PYTHONUTF8':'1'}
commands=[['-m','unittest','discover','-s','tests_p3','-v'],['src/pilot_p3.py']]
if len(sys.argv)>1:commands[1].append(sys.argv[1])
logs=[]
for args in commands:
    result=subprocess.run([sys.executable,*args],cwd=ROOT,env=env,text=True,encoding='utf-8',capture_output=True)
    logs.append('$ python '+' '.join(args)+'\n'+result.stdout+result.stderr)
    print(result.stdout+result.stderr)
    (out/'run_log.txt').write_text('\n'.join(logs),encoding='utf-8')
    if result.returncode:raise SystemExit(result.returncode)
print('Limited P3 reproduced. Full P4-P5 experiments were not run.')
