"""Bounded full-date parallel driver, never scheduled. One working directory per attempt."""
import sys,os,time,shutil,hashlib,json,subprocess as sp,psutil,traceback
import ctypes
from pathlib import Path
here=Path(__file__).resolve().parent;R=here.parents[2];base=R/'data/replay/batch/doc205';code=base/'code';seed=base/'seed'
sys.path.insert(0,str(Path.home()/'.codex/tools/activity'))
import monitor as mon
folder=mon.location(sys.argv[1])
def read(p):
    # Windows can deny a simultaneous open while another process replaces a file.
    for retry in range(120):
        try:return json.loads(p.read_bytes())
        except (PermissionError,FileNotFoundError):
            if retry==119:raise
            time.sleep(.05)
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
               APEX_PORT=str(36000+int(day[5:7])*100+int(day[8:])),APEX_POOL_ASOF='2026-12-28',APEX_PAIR_FROM='2026-10-17',
               APEX_SUMMIT_FROM='2026-10-17',APEX_RULE_TODAY='1',APEX_PRIOR_LEVELS=str(run/'learning/day_levels.json'),
               OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',
               PYTHONIOENCODING='utf8',PYTHONUNBUFFERED='1',PYTHONHASHSEED='0',CODEX_ACTIVITY_FILE=str(mon.progress_file(folder,key)))
    for name in RUNTIME:
        shutil.copyfile(frozen/name,run/name)
    priority=sp.NORMAL_PRIORITY_CLASS if len(leading)<2 else sp.BELOW_NORMAL_PRIORITY_CLASS
    with open(run/'console.log','w',encoding='utf8')as out:
        job=sp.Popen([sys.executable,'-B',str(run/'worker.py'),str(R/'data/ticks'/(day+'.jsonl.gz'))],cwd=code,env=env,stdout=out,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW|priority)
    active[key]=(job,day,run)
    if priority==sp.NORMAL_PRIORITY_CLASS:leading.add(key)
    publish(stage,ram,free,pct,on)
    register(key,name='Full engine · '+day,kind='process',pid=job.pid,detail='Starting 171 native books and isolated accounts')
    log(f'start {day} {job.pid} {key}')
RUNTIME=('worker.py','experiments.py','entry.py','exit_rules.py','speed.py')
def digest(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def resident():
    total=0
    for job,_,_ in active.values():
        if job.poll()is not None:continue
        try:total+=psutil.Process(job.pid).memory_info().rss
        except psutil.NoSuchProcess:continue
    return total/2**20
assert not (base/'cancel').exists()
def alive(identity):
    try:return psutil.Process(identity[0]).create_time()==identity[1]
    except psutil.NoSuchProcess:return False
def legacy():
    # Drain the old batch intact. It never takes work from this controller's queue.
    if not (base/'first16.json').exists():return {}
    original=read(base/'first16.json')
    if not alive(original['controller']):return {}
    current=read(base/'status.json')
    assert current['controller']==original['controller'] and read(base/'control.json')['workers']==0
    assert current['pending']==original['pending']
    assert all(original['running'][k]==v for k,v in current['running'].items())
    assert set(current['done'])|set(current['failed'])|{v[1] for v in current['running'].values()}=={v[1] for v in original['running'].values()}
    return current
prior_run=legacy()
outstanding=prior_run.get('running',{})
reserved={v[1] for v in outstanding.values()}
legacy_pids={v[0] for v in outstanding.values()}
class Adopted:
    """Rejoin an already registered worker after its coordinator exited."""
    def __init__(self,process,path):
        self.process=process;self.pid=process.pid;self.path=path
    def poll(self):
        if self.process.is_running():return None
        return 0 if (self.path/'finished.json').is_file() and not (self.path/'error.txt').exists() else 1
rejoined={}
if (base/'current.json').exists():
    prev=read(base/'current.json')
    if alive(prev['controller']):raise RuntimeError('current controller still running')
    for key,(pid,day,rid) in prev['running'].items():
        if pid in legacy_pids:continue
        path=base/'sessions'/rid
        try:
            process=psutil.Process(pid)
            if str(path/'worker.py') not in process.cmdline():continue
            info=read(path/'input.json')
            assert path.name==day+'_'+key and abs(process.create_time()-info['start'])<600
            assert info['code']==read(base/'strategy2.json')
            rejoined[key]=(Adopted(process,path),day,path)
            reserved.add(day);legacy_pids.add(pid)
        except psutil.NoSuchProcess:pass
for p in psutil.process_iter(['cmdline']):
    if p.pid not in legacy_pids and any(arg.lower().startswith(str(base/'sessions').lower()+os.sep) and arg.lower().endswith(os.sep+'worker.py') for arg in p.info['cmdline'] or []):
        raise RuntimeError(f'worker already running {p.pid}')
frozen=base/'strategy2'
frozen.mkdir(exist_ok=True)
inventory=read(base/'inventory.json')
dates=sorted(k for k,v in inventory.items()if v['eligible'])
assert len(dates)==46
ledger=[(json.loads(line)['day'],line) for line in (seed/'days.jsonl').read_bytes().splitlines(keepends=True)if line.strip()]
for k,h in read(base/'freeze2.json')['files'].items():assert digest(base/k)==h,k
if (base/'current.json').exists():
    s=read(base/'current.json')
    if s.get('controller'):
        pid,stamp=s['controller']
        try:
            if psutil.Process(pid).create_time()==stamp:raise RuntimeError('existing queue controller is running')
        except psutil.NoSuchProcess:pass
    shutil.copyfile(base/'current.json',base/('archive_'+str(time.time_ns())+'.json'))
for name in RUNTIME:
    if not (frozen/name).exists():shutil.copyfile(here/name,frozen/name)
    assert digest(here/name)==digest(frozen/name),name
hashes={f:digest(frozen/f)for f in RUNTIME}
previous=read(base/'strategy.json')
assert all(hashes[k]==previous[k] for k in RUNTIME if k!='worker.py')
def algorithm(path):
    txt=path.read_text('utf8')
    return txt.split('def safe(step):')[0],txt.split('def compact(b):')[1]
assert algorithm(frozen/'worker.py')==algorithm(base/'strategy/worker.py')
assert not (base/'strategy2.json').exists() or read(base/'strategy2.json')==hashes
atomic(base/'strategy2.json',hashes)
active=rejoined;failed={};done={};leading=set(rejoined);registration={}
for key,(proc,day,path) in active.items():log(f'rejoined {day} {proc.pid} {key}')
def register(key,**kwargs):
    try:mon.register(folder,key,**kwargs)
    except (Exception,SystemExit) as e:
        if key not in registration:log(f'panel unavailable for {key}: {type(e).__name__}')
        registration[key]=kwargs
    else:registration.pop(key,None)
for x in (base/'sessions').glob('*/finished.json'):
    assert read(x.parent/'input.json')['code'] in (hashes,previous)
    day=read(x)['day']
    if day not in reserved:
        assert day not in done
        done[day]=x.parent.name
ordered=['2026-'+x for x in ('12-24','12-08','11-17','12-23','12-10','12-01','11-03','12-11','10-21','12-18','10-28','11-25','11-12','12-21','12-15','12-22')]
pending=[d for d in dict.fromkeys(['2026-12-03','2026-11-13']+ordered+sorted(dates,key=lambda d:-inventory[d]['size'])) if d not in done and d not in reserved]
assert set(pending)==set(dates)-set(done)-reserved
start=time.time();last_launch=0;prior=None;last_event=0;controller=[os.getpid(),psutil.Process().create_time()]
def publish(stage,ram,free,pct,on):
    running={**outstanding,**{k:[j.pid,d,str(p.name)]for k,(j,d,p)in active.items()}}
    days=pending+list(done)+list(failed)+[v[1] for v in running.values()]
    assert len(days)==len(set(days))==46 and set(days)==set(dates)
    s=dict(start=start,now=time.time(),controller=controller,pending=pending,done=done,failed=failed,stage=stage,ac=on,percent=pct,
            running=running,legacy=len(outstanding),freeMB=ram,cpu=psutil.cpu_percent(),freeGB=free)
    atomic(base/'current.json',s)
    if 'CODEX_ACTIVITY_FILE'in os.environ:
        atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(completed=len(done),total=46,stage=stage))
def collect():
    for k,(proc,d,path)in list(active.items()):
        rc=proc.poll()
        if rc is None:continue
        ok=rc==0 and (path/'finished.json').exists()
        (done if ok else failed)[d]=path.name
        register(k,status='done' if ok else 'stopped'if rc==55 else 'failed',
             detail='All parts, cash and control reconciled' if ok else 'Excluded from comparison · '+str(rc))
        log(f'end {d} {rc} {path.name}')
        del active[k];leading.discard(k)
def power():
    global prior,last_event
    try:bt=psutil.sensors_battery()
    except (OSError,psutil.Error):bt=None
    pct=bt.percent if bt else -1;on=bool(bt and bt.power_plugged is True)
    if on!=prior or time.time()-last_event>120:
        last_event=time.time();prior=on;log(f'queue2 ac={on} charge={pct} active={len(active)} legacy={len(outstanding)} completed={len(done)}')
    return pct,on
awake=ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
try:
    while active or pending or outstanding:
        if outstanding:
            older=legacy()
            if not older:raise RuntimeError('prior controller ended before its workers')
            outstanding=older['running']
            done.update(older['done']);failed.update(older['failed'])
        for key,fields in list(registration.items()):register(key,**fields)
        collect()
        pct,on=power()
        settings=read(base/'control.json') if (base/'control.json').exists()else {}
        cap=min(os.cpu_count(),settings.get('concurrent',16))
        available=max(1,cap-len(outstanding)) if cap else 0
        ram=round(psutil.virtual_memory().available/1048576);free=round(shutil.disk_usage(base).free/2**30,1)
        stopping=(base/'cancel').exists()
        source='AC' if on else 'Battery' if pct>=0 else 'Power unknown'
        stage=f'{len(active)} running + {len(outstanding)} prior · {len(pending)} queued · {len(failed)} flagged · {ram} MiB available · {source} {pct}%'
        publish(stage,ram,free,pct,on)
        if (stopping or len(failed)>=2) and not active and not outstanding:break
        if not stopping and not registration and pending and len(active)<available and len(failed)<2 and free>5:
            # Budget for later photos and for native day-end serialization.
            rss=resident()
            if ram>2150 and ram+rss>1550+535*(len(active)+1) and time.time()-last_launch>=4:
                spawn(pending.pop(0));last_launch=time.time()
        time.sleep(2)
    collect();publish('Complete' if len(done)==46 else 'Interrupted or flagged',ram,free,pct,on)
finally:
    if awake:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
print('Completed',len(done),'flagged',len(failed),'remaining',len(pending))
sys.exit(int(len(done)!=46))
