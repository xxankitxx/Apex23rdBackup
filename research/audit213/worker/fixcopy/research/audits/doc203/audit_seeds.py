from pathlib import Path
import json,hashlib,shutil,time,psutil
b=Path("data/replay/batch/doc203");seed=b/'seed'; f=json.loads((b/'freeze.json').read_bytes())
for name in ('fall_levels','bench','expiry_switch'):
 t=seed/(name+'.json');shutil.copyfile(Path("data/learning")/t.name,t)
 f['files'][str(t.relative_to(b))]=hashlib.sha256(t.read_bytes()).hexdigest()
def read(x):return json.loads(x.read_bytes())
days=[k for k,v in read(b/'inventory.json').items()if v['eligible']]
levels=read(seed/'fall_levels.json')['days'];noise=read(seed/'noise_band.json')['days']
assert all(levels[d]['asof']<d for d in days if d in levels) and all(noise[d]['to']<d for d in days)
print('prior-only checks passed',len(days),'no level block:',[d for d in days if d not in levels])
assert all(hashlib.sha256((b/k).read_bytes()).hexdigest()==v for k,v in f['files'].items())
(b/'freeze2.json').write_text(json.dumps(f))
assert not list((b/'sessions').glob('*/finished.json'))
(b/'stop').touch()
print('pilot stopped at next pulse',flush=True)
