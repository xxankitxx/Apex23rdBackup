"""Isolated synthetic callback and observer stress check. Requires only a public
ICICI SecurityMaster.zip. Uses no broker SDK login, sockets or recorded data.
"""
from pathlib import Path
import os
import sys
import time
import json
import gzip
import tempfile
import zipfile
import threading
import subprocess
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
DAY = "2026-12-22"
LEGS=[f"{k}|{rr}" for k in range(24900,26301,50) for rr in ('CE','PE')]
EIGHT=[f"{25600+(50 if rr=='PE' else -50)*n}|{rr}" for rr in ('CE','PE') for n in (0,1,2,-1)]


def published(path):
    # Mirror the dashboard gateway's brief retry on a Windows file swap.
    for attempt in range(4):
        try:
            return json.loads(path.read_text(encoding='utf-8'))
        except PermissionError:
            if attempt==3:
                raise
            time.sleep(.005)


def probe(name):
    """Fixed rate, separate reader using the engine's actual table access, no trading loop."""
    from apex.table import Table
    t=Table(name=name)
    results=[]
    try:
        print('ready',flush=True)
        due=time.perf_counter()
        while not t.c('stop') and len(results)<3000:
            time.sleep(max(0,due-time.perf_counter()))
            before=time.perf_counter()
            t.snapshot()
            results.append((before, round((before-due)*1000,3),
                            round((time.perf_counter()-before)*1e6,1),t.last_torn))
            due+=.1
    finally:
        t.close()
    print(json.dumps(results))


def child():
    from apex import config, breadth_live, dashboard_anchors, table
    config.STATIC_DIR = os.environ['APEX_DATA']
    config.now_ist = lambda: datetime(2026,12,22,10,29,57,tzinfo=config.IST)
    # Construct full windows before the callback test so it exercises an actual
    # minute close and rolling anchor selection under load. No tape/market files.
    swings=dashboard_anchors.OptionSwings()
    prior={DAY+'|'+k:(140.,10000.) for k in LEGS}
    start=74*60+57
    for slot in range(start-44*60-57,start):
        values={DAY+'|'+k:('',141+(slot//60+j)%9,141.,slot+1) for j,k in enumerate(LEGS)}
        swings.update(slot,DAY,0,values,prior)
    dashboard_anchors.OptionSwings=lambda:swings
    offset=config.now_ist().timestamp()-time.time()
    real=time.time
    time.time=lambda:real()+offset
    def candles(basket, auth, stop):
        assert auth=={'user':'dummy','token':'dummy'}
        while not stop.is_set():
            now=time.time()
            date=datetime.fromtimestamp(now,config.IST).strftime('%Y-%m-%d %H:%M:%S')
            for name in basket.rooms:
                basket.receive(f'NSE,{name},99,102,100,101,8,{date},1SEC',basket.generation,now)
            stop.wait(.25)
    breadth_live.listen=candles
    breadth_live.main(sys.stdin.buffer)


def check(folder, archive):
    os.environ.update(APEX_DATA=folder,APEX_NIFTY50='1',APEX_PORT='31485')
    from apex import config, breadth_live, feed_breeze, table
    from apex.feed_core import Registry, HotStats, Recorder
    config.TICKS_DIR=folder
    assert Path(config.LEARN_DIR).parent==Path(folder)
    (Path(config.LEARN_DIR)/'fall_levels.json').write_text(json.dumps({
        'next':dict(expiry=DAY,asof='2026-12-21',avwap={k:[140,10000,-1] for k in LEGS})}))
    config.SHM_TABLE='obs_'+uuid.uuid4().hex
    sdk=SimpleNamespace(SocketEventBreeze=type('Events',(),{}),zip=archive)
    mock=SimpleNamespace(breeze_connect=sdk,config=SimpleNamespace(ISEC_NSE_CODE_MAP_FILE={'nse':'NSEScripMaster.txt'}))
    sys.modules['breeze_connect']=mock
    t=table.Table(create=True,name=config.SHM_TABLE)
    observer=threading.Event()
    t.set('feed_state',2)
    watch=None
    probe_process=None
    child_process=[]
    popen=subprocess.Popen
    def private_popen(args,**kwargs):
        if args[-1]!='apex.breadth_live':
            return popen(args,**kwargs)
        assert 'dummy' not in str(args)
        proc=popen([sys.executable,'-B',__file__,'--worker',config.SHM_TABLE],**kwargs)
        child_process.append(proc)
        return proc
    try:
        rig=feed_breeze.BreezeFeed.__new__(feed_breeze.BreezeFeed)
        rig.t=t
        rig.reg=Registry()
        rig.bad_packets=0
        rig.lock=threading.Lock()
        rig.hot=HotStats(t)
        idx=rig.reg.add('HDFCBANK|EQ','eq','HDFCBANK','4.1!1333',seg='eq')
        fut=rig.reg.add('NIFTY|FUT','fut','NIFTY','',expiry='2026-12-29')
        options=[rig.reg.add('NIFTY|OPT|'+DAY+'|'+k,'opt','NIFTY','',expiry=DAY,week=0) for k in LEGS]
        rig.reg.save(t)
        rig.hook()
        fn=sdk.SocketEventBreeze.on_message
        runs=2 if '--repeat' in sys.argv else 1
        observed=[]
        intervals=[]
        probe_process=popen([sys.executable,'-B',__file__,'--probe',config.SHM_TABLE],
                            stdout=subprocess.PIPE,text=True)
        assert probe_process.stdout.readline().strip()=='ready'
        def refresh():
            stamp=datetime(2026,12,22,10,29,57,tzinfo=config.IST).timestamp()+time.time()-start_child-1
            for row,price in [(fut,25600),*((row,141) for row in options)]:
                t.begin(row)
                t.rows['ltp'][row]=price
                t.rows['avg'][row]=price
                t.rows['ttq'][row]=10000
                t.rows['ltt'][row]=int(stamp)
                t.end(row,int(stamp*1e9))
        alternate='--alternate' in sys.argv
        def batch(label,n=50000):
            t.rows[idx]=t.rows[options[-1]+1]
            rig.rec=Recorder('fixture-'+label)
            assert Path(rig.rec.path).parent==Path(folder)
            durations=[]
            start=time.perf_counter()
            for i in range(1,n+1):
                data=['4.1!1333',1700,1712.5,1720,1690,.5,1712.4,100,1712.6,120,5,1705,
                      i,5000,6000,0,'',0,0,1760000000,1700]
                before=time.perf_counter_ns()
                fn(None,data)
                durations.append((time.perf_counter_ns()-before)/1000)
            elapsed=time.perf_counter()-start
            intervals.append((label,start,start+elapsed))
            rig.rec.stop()
            assert not rig.rec.dropped and not rig.bad_packets
            assert t.rows['ttq'][idx]==n
            with gzip.open(rig.rec.path,'rt',encoding='utf8') as f:
                actual=[r['d'][12] for r in map(json.loads,f) if r['k']=='p']
            assert actual==list(range(1,n+1))
            times=sorted(durations)
            observed.append((label,times[n//2],times[int(n*.99)]))
            print(label,len(actual),'ordered. callback median/p99 us',times[n//2],times[int(n*.99)],'elapsed',round(elapsed,3),flush=True)
        for i in range(runs):
            batch('before'+str(i))
        start_child=time.time()
        refresh()
        with patch('subprocess.Popen',private_popen):
            watch=threading.Thread(target=breadth_live.launch,args=(SimpleNamespace(user_id='dummy',session_key='dummy'),DAY,observer))
            watch.start()
            path=Path(folder)/'live'/'nifty_breadth_31485.json'
            for _ in range(140):
                if path.exists():
                    data=published(path)
                    if data['resolved']==50 and all(row[3] for row in data['stocks']) and data['anchors']:
                        break
                time.sleep(.1)
            else:
                raise AssertionError(('Isolated observer failed to publish all 50',
                                      [p.name for p in Path(folder).rglob('*')],
                                      [p.poll() for p in child_process],
                                      path.read_text()[:360] if path.exists() else None))
            assert 'dummy' not in json.dumps(data)
            assert data['anchors']['future']['today']==25600
            assert data['anchors']['options']['25500|CE'][0]==141
            assert rig.reg.by_token=={'eq':{'1333':idx},'fo':{}}
            confirmed=False
            order='0110100101101001' if alternate else None
            for i in range(len(order) if alternate else runs*2):
                if alternate:
                    print('PANEL',order[i],flush=True)
                    assert sys.stdin.readline().strip()=='ready'
                refresh()
                batch(('during'+order[i]+'-' if alternate else 'during')+str(i))
                snap=published(path)['anchors']
                if snap and snap.get('swings') and snap['swings']['through']=='10:30':
                    rows=snap['swings']['rows']
                    if 'FUT' in snap['marks'] and all(k in rows and k in snap['marks']
                            and len(rows[k]['pivots'])==2 and 'timing' in rows[k] for k in EIGHT):
                        confirmed=True
            assert confirmed,'Synthetic minute did not publish both swings for all eight contracts'
            print('Verified 8 timing windows, 9 marks and 16 swing lines at the minute close with',len(LEGS),'option histories.')
            assert published(path)['made']>data['made']
            observer.set()
            watch.join(5)
            assert not watch.is_alive()
            for i in range(runs):
                batch('after'+str(i))
            t.set('stop',1)
            samples=json.loads(probe_process.communicate(timeout=8)[0])
            import statistics
            for active in (['during0-', 'during1-'] if alternate else [False,True]):
                def include(label):
                    return label.startswith(active) if alternate else label.startswith('during')==active
                values=[r for r in observed if include(r[0])]
                print('active',active,'median across batches',*[round(statistics.median(r[k] for r in values),2) for k in (1,2)])
                sampled=[r for r in samples if any(include(a) and s<=r[0]<e for a,s,e in intervals)]
                assert sampled
                print('10Hz reader',len(sampled),'torn',sum(r[3] for r in sampled),
                      'p50/p95 wake ms, p50/p95 snapshot us',
                      *[sorted(r[k] for r in sampled)[int(len(sampled)*q)] for k in (1,2) for q in (.5,.95)])
            print('Observer',data['resolved'],'symbols. No added primary registrations or dropped synthetic ticks.')
    finally:
        observer.set()
        t.set('stop',1)
        if probe_process and probe_process.poll() is None:
            probe_process.communicate(timeout=8)
        if watch:
            watch.join(5)
        t.close()
        t.unlink()
        for proc in child_process:
            assert proc.poll() is not None


if __name__=='__main__':
    if sys.argv[1]=='--probe':
        probe(sys.argv[2])
    elif sys.argv[1]=='--worker':
        from apex import config
        config.SHM_TABLE=sys.argv[2]
        child()
    else:
        with tempfile.TemporaryDirectory() as folder,zipfile.ZipFile(sys.argv[1]) as archive:
            check(folder,archive)
