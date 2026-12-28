"""Bounded full-date parallel driver, never scheduled. One working directory per attempt."""
import sys,os,time,shutil,hashlib,json,subprocess as sp,psutil,traceback
from replay_power import PowerGate
from pathlib import Path
here=Path(__file__).resolve().parent;R=here.parents[2];base=R/'data/replay/batch/doc203';code=base/'code';seed=base/'seed'
sys.path.insert(0,str(Path.home()/'.codex/tools/activity'))
import monitor as mon
folder=mon.location(sys.argv[1])
def read(p):return json.loads(p.read_bytes())
def atomic(p,obj):
    tmp=p.with_suffix('.writing')
    tmp.write_text(json.dumps(obj,ensure_ascii=False),'utf8')
    for retry in range(40):
        try:os.replace(tmp,p);return
        except PermissionError:
            if retry==39:raise
            time.sleep(.05)
def log(msg):
    with open(base/'events.txt','a',encoding='utf8') as f:print(time.strftime('%F %T') if os.name!='nt' else time.strftime('%Y-%m-%d %H:%M:%S'),msg,file=f)
def prepare(day,run):
    l=run/'learning';l.mkdir(parents=True);(run/'summit').mkdir()
    def prior(z):return {k:v for k,v in z.items() if k<day}
    atomic(l/'state.json',dict(champion='conductor',registered='2026-10-17',champion_since='2026-10-17',gates=[],retired=[],candidates={},log=[]))
    atomic(l/'day_levels.json',prior(read(seed/'day_levels.json')))
    shutil.copyfile(seed/'defects.json',l/'defects.json')
    for name in ['clock_norms.json','avwap_bars.json','noise_band.json']:
        raw=read(seed/name)
        if name=='noise_band.json':
            obj=raw['days'][day];assert obj['to']<day
            raw['days']={day:obj};raw.pop('next',None)
        else:raw['days']=prior(raw['days'])
        atomic(l/name,raw)
    fall=read(seed/'fall_levels.json')
    block=fall['days'].get(day)
    if block:
        assert block['asof']<day
        atomic(l/'fall_levels.json',dict(version=fall['version'],days={day:block}))
    bench=read(seed/'bench.json')
    bench['books']={k:[t for t in v if t[0]<day] for k,v in bench['books'].items()}
    atomic(l/'bench.json',bench)
    atomic(l/'expiry_switch.json',prior(read(seed/'expiry_switch.json')))
    atomic(run/'summit/ranges.json',prior({**read(seed/'historic_ranges.json'),**read(seed/'ranges.json')}))
    with (l/'days.jsonl').open('wb')as out:
        for d,b in ledger:
            if d<day:out.write(b)
def spawn(day):
    key='r'+day[5:].replace('-','')+'_'+str(time.time_ns())[-7:]
    run=base/'sessions'/(day+'_'+key);prepare(day,run)
    env={k:v for k,v in os.environ.items() if not k.startswith(('APEX_','PYTHONPATH'))}
    env.update(APEX_SUMMIT_LIVE='entry_plan_pressure',APEX_FAST='1',APEX_DATA=str(run),APEX_RESEARCH=str(R/'data/research'),
               APEX_PORT=str(34000+int(day[5:7])*100+int(day[8:])),APEX_POOL_ASOF='2026-12-28',APEX_PAIR_FROM='2026-10-17',
               APEX_SUMMIT_FROM='2026-10-17',APEX_RULE_TODAY='1',APEX_PRIOR_LEVELS=str(run/'learning/day_levels.json'),
               OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',
               PYTHONIOENCODING='utf8',PYTHONUNBUFFERED='1',PYTHONHASHSEED='0',CODEX_ACTIVITY_FILE=str(mon.progress_file(folder,key)))
    for name in ('worker.py','replay_power.py'):
        shutil.copyfile(here/name,run/name)
    with open(run/'console.log','w',encoding='utf8')as out:
        job=sp.Popen([sys.executable,'-B',str(run/'worker.py'),str(R/'data/ticks'/(day+'.jsonl.gz'))],cwd=code,env=env,stdout=out,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW|sp.BELOW_NORMAL_PRIORITY_CLASS)
    active[key]=(job,day,run)
    mon.register(folder,key,name='Full engine · '+day,kind='process',pid=job.pid,detail='Starting 9 paper accounts and source books')
    log(f'start {day} {job.pid} {key}')
def state():
    return dict(start=start,deadline=deadline,now=time.time(),pending=pending,done=done,failed=failed,
                running={k:[j.pid,d,str(p.name)]for k,(j,d,p) in active.items()},
                freeMB=round(psutil.virtual_memory().available/1048576),cpu=psutil.cpu_percent(),freeGB=round(shutil.disk_usage(base).free/1073741824,1))
def publish():
    s=state();atomic(base/'status.json',s)
    if 'CODEX_ACTIVITY_FILE' in os.environ:
        atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(completed=len(done),total=len(eligible),stage=f"{len(active)} concurrent dates · {len(pending)} queued · {len(failed)} flagged · {s['freeMB']} MiB available"))
def collect():
    for k,(p,d,r) in list(active.items()):
        rc=p.poll()
        if rc is None:continue
        ok=rc==0 and (r/'finished.json').is_file()
        (done if ok else failed)[d]=r.name
        mon.register(folder,k,status='done' if ok else 'stopped' if rc==55 else 'failed',detail='Completed · accounting reconciled' if ok else 'Incomplete · excluded from results')
        log(f'end {d} {rc} {r.name}')
        del active[k]
inventory=read(base/'inventory.json')
eligible=sorted(k for k,v in inventory.items()if v['eligible'])
assert not (base/'stop').exists()
assert not any(psutil.pid_exists(pid) and str(base/'sessions'/rid/'worker.py') in psutil.Process(pid).cmdline() for pid,d,rid in (read(base/'status.json')['running'].values() if (base/'status.json').exists() else []))
ledger=[(json.loads(line)['day'],line) for line in (seed/'days.jsonl').read_bytes().splitlines(keepends=True) if line.strip()]
done={};failed={};active={}
for f in (base/'sessions').glob('*/finished.json'):done[read(f)['day']]=f.parent.name
order=['12-24','12-23','12-22','12-21','12-18','12-01','12-10','11-03','11-12','11-23','10-23','10-28','12-15','12-11','11-30','10-21']
priority=['2026-'+d for d in order]
pending=[x for x in priority+list(reversed(eligible)) if x not in done]
pending=list(dict.fromkeys(pending))
assert set(pending)==set(eligible)-set(done)
start=time.time()
deadline=start+28800
if (base/'campaign.json').is_file():
    meta=read(base/'campaign.json');start=meta['start'];deadline=meta['deadline']
else:atomic(base/'campaign.json',dict(start=start,deadline=deadline))
power=PowerGate()
try:
    while pending or active:
        collect();publish()
        now=time.time();settings=read(base/'control.json') if (base/'control.json').exists() else {}
        cap=min(os.cpu_count(),settings.get('workers',14))
        if now>=deadline or (base/'stop').exists():
            (base/'stop').touch()
            if not active:break
        elif not power.ready():
            if 'CODEX_ACTIVITY_FILE' in os.environ:
                atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(completed=len(done),total=len(eligible),stage=power.reason))
        elif pending and len(active)<cap and psutil.virtual_memory().available>2200*1048576 and shutil.disk_usage(base).free>5*1024**3 and (len(failed)<2 or settings.get('allow',0)>len(failed)):
            spawn(pending.pop(0));time.sleep(1.1);continue
        if not active and (len(failed)>=2 or cap==0):break
        time.sleep(4)
    publish()
finally:
    publish()
print('Completed',len(done),'flagged',len(failed),'pending',len(pending))
