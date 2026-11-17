"""Reproduce P1, P2 and mathematical controls from the bundled bounded sample."""
from pathlib import Path
import hashlib,json,subprocess,sys,platform

ROOT=Path(__file__).resolve().parent
manifest=json.loads((ROOT/'data/metadata/manifest.json').read_text())
for member in manifest['members']:
    p=ROOT/f'data/raw/{member["station_id"]}.csv'
    if hashlib.sha256(p.read_bytes()).hexdigest()!=member['subset_sha256']:
        raise SystemExit(f'Source sample checksum mismatch: {p.name}')
for name,record in manifest['metadata'].items():
    if hashlib.sha256((ROOT/'data/metadata'/name).read_bytes()).hexdigest()!=record['sha256']:
        raise SystemExit(f'Metadata checksum mismatch: {name}')
out=ROOT/'outputs';out.mkdir(exist_ok=True)
logs=[]
for args in [['src/validate_p1.py'],['src/control_p2.py'],['-m','unittest','discover','-s','tests','-v']]:
    r=subprocess.run([sys.executable,*args],cwd=ROOT,text=True,capture_output=True)
    logs.append('$ python '+' '.join(args)+'\n'+r.stdout+r.stderr)
    print(r.stdout+r.stderr)
    if r.returncode:
        (out/'run_log.txt').write_text('\n'.join(logs));raise SystemExit(r.returncode)
(out/'run_log.txt').write_text('\n'.join(logs))
import pandas,numpy
(out/'environment.json').write_text(json.dumps({'python':sys.version,'platform':platform.platform(),'pandas':pandas.__version__,'numpy':numpy.__version__},indent=2))
print('P1 and P2 reproduced. P3-P5 are not run by this package.')
