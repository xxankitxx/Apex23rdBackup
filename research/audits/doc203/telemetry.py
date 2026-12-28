"""Log useful throughput and anomalies for this one bounded run. No changes to running engine state."""
import time,json,sys,psutil,os,datetime,shutil,re
from pathlib import Path
B=Path(__file__).resolve().parents[3]/'data/replay/batch/doc203'
def read(f,default=None):
    try:return json.loads(f.read_bytes())
    except (OSError,ValueError):return default
def atomic(p,x):
    tmp=p.with_suffix('.next');tmp.write_text(json.dumps(x),'utf8')
    for retry in range(40):
        try:tmp.replace(p);return
        except PermissionError:
            if retry==39:raise
            time.sleep(.05)
def collect():
    s=read(B/'status.json',{}); now=time.time()
    rows={};flags={}
    for _,(pid,d,rid)in s.get('running',{}).items():
        r=B/'sessions'/rid;z=read(r/'pulse.json')
        if not z: continue
        try:p=psutil.Process(pid);ram=int(p.memory_info().rss/1048576);cpu=p.cpu_times().user
        except psutil.Error:continue
        rows[d]=[z["at"],z["steps"],z["packets"],z["market"],sum(z["closed"].values()),ram,int(cpu)]
        if now-z['at']>240:flags[d]='stale pulse'
        log=r/'logs'/'engine.log'
        if log.is_file():
            with log.open('rb')as f:
                f.seek(max(0,log.stat().st_size-65536))
                text=f.read().decode('utf8','replace')
                bad=[l[:190]for l in text.splitlines()if re.search(r'Error:|Exception|Traceback|\bfailed\b|no trade possible today',l)]
                if bad:flags[d]=bad[-1]
    for f in [*(B/'frames').glob('*.error'),*(B/'ledger').glob('*.error')]:
        flags[f.name]=f.parent.name+' failed'
    z=dict(at=now,free=s.get('freeMB'),cpu=s.get('cpu'),disk=s.get('freeGB'),done=len(s.get('done',{})),flagged=s.get('failed'),rows=rows,errors=flags,
           frames=len(list((B/'frames').glob('????-??-??.json'))),orders=len(list((B/'ledger').glob('????-??-??.json'))))
    with open(B/'throughput.jsonl','a')as f:f.write(json.dumps(z)+'\n')
    if os.environ.get('CODEX_ACTIVITY_FILE'):
        end=read(B/'campaign.json')
        atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(stage=f"{len(rows)} dates · {z['frames']} tapes audited · {z['orders']} alternative ledgers · {len(flags)} warnings",completed=int(now-end['start']),total=28800))
    return z
if __name__=='__main__':
    end=read(B/'campaign.json')['deadline']
    if '--once' in sys.argv:
        z=collect();print(z['errors'],z['frames']);raise SystemExit()
    while time.time()<end and not (B/'stop').exists():
        collect();time.sleep(max(1,min(180,end-time.time())))
    collect();print('Health log saved')
