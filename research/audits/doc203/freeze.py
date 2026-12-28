from pathlib import Path
import sys,shutil,hashlib,json,subprocess,gzip,time
R=Path(__file__).resolve().parents[3];base=R/'data/replay/batch/doc203';src=Path(sys.argv[1])
code=base/'code';seed=base/'seed'
def write(path,d):path.parent.mkdir(exist_ok=True,parents=True);path.write_text(json.dumps(d,ensure_ascii=False),'utf8')
def digest(path):
    with open(path,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=src).decode().strip()=='5ffc5bab219f0bd31e33530f5349dc8b6f61d62b'
base.mkdir(exist_ok=False)
shutil.copytree(src/'apex',code/'apex',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
p=code/'apex/engine/council/c20_9x.py'
s=p.read_bytes()
assert s.count(b'2026-11-21')==2
p.write_bytes(s.replace(b'2026-11-21',b'2026-10-17'))
seed.mkdir()
for f in ['day_levels.json','defects.json','clock_norms.json','noise_band.json','days.jsonl','avwap_bars.json','fall_levels.json','bench.json','expiry_switch.json']:
    shutil.copyfile(R/'data/learning'/f,seed/f)
shutil.copyfile(R/'data/summit/ranges.json',seed/'ranges.json')
shutil.copyfile(R/'research/rest17dec/ranges/ranges.json',seed/'historic_ranges.json')
inputs={}; ticks=R/'data/ticks'
for t in sorted(ticks.glob('????-??-??.jsonl.gz')):
    day=t.name[:10]
    parts=sorted(ticks.glob(day+'*.jsonl.gz'))
    total=sum(f.stat().st_size for f in parts)
    if total<1e6:
        assert not any(json.loads(l).get('k')=='p' for f in parts for l in gzip.open(f))
    inputs[day]=dict(parts=[f.name for f in parts],size=total,eligible=total>=1e6)
write(base/'inventory.json',inputs)
files={str(f.relative_to(base)):digest(f) for d in [code,seed] for f in d.rglob('*') if f.is_file()}
write(base/'freeze.json',dict(head='5ffc5bab219f0bd31e33530f5349dc8b6f61d62b',files=files,pre21ExitOverride=True,time=time.time()))
print(len(inputs),sum(x['eligible'] for x in inputs.values()),len(files))
