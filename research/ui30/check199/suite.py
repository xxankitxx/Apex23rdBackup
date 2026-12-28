"""Offline dashboard fixtures, never read saved sessions or start a market gateway."""
import json, os, subprocess, sys, time
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[2]
skip={'live187_flicker_measure.cjs','sold_receipt_25dec.cjs'}
cases=[p for p in sorted((root/'tests').glob('*.cjs')) if p.name not in skip]
cases.extend([here/n for n in ('levels.cjs','extremes.cjs','extremes_extra.cjs','observer.cjs','score.cjs') if (here/n).exists()])
if len(sys.argv)>1: cases=[p for p in cases if p.name in sys.argv[1:]]
assert cases
results=[]
for i,p in enumerate(cases):
    f=os.getenv("CODEX_ACTIVITY_FILE")
    if f:
        q=Path(f+'.tmp')
        q.write_text(json.dumps(dict(stage='Dashboard unit tests · '+p.stem,completed=i,total=len(cases))))
        q.replace(f)
    r=subprocess.run(['node',str(p)],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),timeout=90,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    o=r.stdout.decode('utf8','replace')
    results.append((p.name,r.returncode,o[-1100:] if r.returncode else o.strip().splitlines()[-1:] ))
    if r.returncode: print('FAILED',p.name,o[-500:],flush=True)
print(len(cases),'files,',sum(bool(x[1]) for x in results),'failed')
(here/('suite.json' if len(sys.argv)==1 else 'rechecks.json')).write_text(json.dumps(results,indent=1,ensure_ascii=False),encoding='utf8')
sys.exit(int(any(x[1] for x in results)))
