"""Read-only Doc 269 result validation. No engine, worker, traffic or trading data."""
import sys
import argparse
import io
from contextlib import redirect_stdout
from pathlib import Path
from hashlib import sha256
import json
from collections import Counter, defaultdict
import math
import statistics
import tempfile
import subprocess
import check268 as prior
import launch268
from check260 import stats
from supplement268 import method, observations
import arrival269
from channel259 import COUNTERS
import channel269
import attribution269
import seal273

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/evidence269'
OLD=OUT.parent/'evidence268'
SIDES=('before','after')
def read(d,key):
    return json.loads((d/(key+'.json')).read_bytes())
def load(key):
    return read(OUT,key)
def digest(file):
    return sha256(file.read_text(encoding='utf8').encode()).hexdigest()
def recover(d,target):
    changed=read(d,'source')
    current=read(d,'sources')
    assert set(changed)=={k for k,x in current.items() if x['before']!=x['after']}
    assert len(current)==42 and all(changed[k]==current[k] for k in changed)
    for filename,entry in current.items():
        assert filename.startswith('apex/') and '..' not in filename
        file=target/filename
        assert digest(file)==entry['after'],filename
    patch=(d/'restore-control.patch').read_bytes().replace(b'\r\n',b'\n')
    subprocess.run(['git','apply','--no-index','--whitespace=nowarn','-'],input=patch,cwd=target,check=True)
    for filename,entry in current.items():
        assert digest(target/filename)==entry['before'],filename
    return method(target,legacy=True)

def control():
    audit=load('since01Jan')
    assert audit['base'].startswith('19acc0ff') and len(audit['files'])==39
    for name,row in audit['files'].items():
        assert name.startswith('apex/') and '..' not in name
        assert digest(ROOT/name)==row['sha256LF'],name
    assert set(load('source'))<=set(audit['files'])
    with tempfile.TemporaryDirectory(prefix='audit269-') as path:
        scratch=Path(path)
        for name in load('sources'):
            assert name.startswith('apex/') and '..' not in name
            dst=scratch/name
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes((ROOT/name).read_text(encoding='utf8').encode())
        prev=recover(OUT,scratch)
        assert read(OLD,'concurrent')['runs'][0]['methods']==[recover(OLD,scratch),prev]
        return [prev,method(ROOT,legacy=True)]

def host(name):
    v=load('host-'+name)
    h=v['rows']
    assert v['status']==0 and h and all(x['end']>x['start'] for x in h)
    assert all(x['end']==y['start'] for x,y in zip(h,h[1:]))
    inside(name,h[0]['start'],h[-1]['end'])
    return h

def inside(name,first,last):
    # Monotonic Windows QPC milliseconds and Unix timer seconds. Cross-check
    # collection intervals, including the preliminary runs with the same
    # static module fingerprint, against the independently recorded job.
    entry=load('timing')[name]
    offset=load('clock-origin')['epoch']
    assert entry['started'] <= offset+first/1000 <= offset+last/1000 <= entry['ended'], name

def chronological(pairs,hz,reverse):
    prev=0
    for i,(a,b) in enumerate(pairs):
        if ((i+(i//hz if hz%2==0 else 0))&1)^reverse:
            a,b=b,a
        assert prev<=a['at'] and a['at']+a['elapsed']<=b['at']
        prev=b['at']+b['elapsed']

def describe(rows):
    v=[r['elapsed'] for r in rows]
    y=stats(v)
    y['observedGc']=sum(t['gc']>0 for t in rows)
    y['over100withGc']=sum(t['gc']>0 and t['elapsed']>100 for t in rows)
    return y

def subgroups(rows):
    out={}
    for k,group in rows.items():
        if not group:continue
        splits={side:describe([a[side] for a in group]) for side in SIDES}
        dt=[a['after']['elapsed']-a['before']['elapsed'] for a in group]
        out[k]=dict(**splits,delta=round(statistics.median(dt),6),faster=sum(y<0 for y in dt))
    return out

def buckets(groups,items,width,hz):
    for i,x in enumerate(items):
        if i<10*hz:continue
        assert x['i']==i
        a,b=x['before'],x['after']
        assert (a['io'] or {}).get('bytes')==(b['io'] or {}).get('bytes')
        for part in ('all',str(width),attribution269.phase(i,hz),'writing' if a['io'] else 'other'):
            groups[part].append(x)
        if i==232*hz-1:groups['terminal'].append(x)

def spec(job,runs):
    assert [x['spec'] for x in runs]==[s for s in job['command'] if '@' in s], job
    for r in runs:
        parts=r['spec'].removesuffix('r').split('@')
        assert [int(parts[0]),int(parts[1]),int(parts[2]) if len(parts)>2 else 0]==[r['width'],r['hz'],r['reverse']]

def paired(name,jobs,methods):
    data=load(name)
    assert data['flags']==['--max-old-space-size=96','--max-semi-space-size=16','--no-lazy']
    groups=defaultdict(list)
    h=host(name)
    spec(jobs[name],data['runs'])
    reference='alt5' if name=='sameIndependent' else name.removesuffix('Reverse').removesuffix('Control')
    identical=name=='sameIndependent' or name.endswith('Control')
    if name.endswith('Control'):
        assert 'tests/twins269.cjs' in jobs[name]['command']
    ref=read(OLD,reference)['runs']
    for number,run in enumerate(data['runs'],1):
        hz=run['hz']
        assert run['width']==150
        assert bool(run.get('interleaved')) == (not name.startswith(('iso','imageSeq')))
        source=next(x for x in ref if x['spec']==run['spec'])
        for idx,side in enumerate(SIDES):
            x=run[side]
            observations(x)
            assert x['accepted']==len(x['rows'])==232*hz
            assert x['methods']==[methods[0 if identical else idx]]
            assert x['image']==name.startswith('image')
            assert x['spec']==run['spec'] and x['build']==side
            for k in ('hash','snapshotHash','held','ledger','changes'):
                assert x[k]==source[side][k]==run['before'][k], (name,k)
            assert all(t['i']==i and t['elapsed']>0 and 0<=t['gc']<=t['elapsed'] and
                       h[0]['start']<=t['at']<t['at']+t['pre']/1000+t['elapsed']<=h[-1]['end']
                       for i,t in enumerate(x['rows']))
        x,y=[run[k]['rows'] for k in SIDES]
        if not run.get('interleaved'):
            u,v=(y,x) if run['reverse'] else (x,y)
            assert u[-1]['at']+u[-1]['elapsed']<v[0]['at']
            for arm in [x,y]:
                assert all(a['at']+a['elapsed']<=b['at'] for a,b in zip(arm,arm[1:]))
        else:
            chronological(zip(x,y,strict=True),hz,run['reverse'])
        pairs=[{'before':a,'after':b,'i':i} for i,(a,b) in enumerate(zip(x,y,strict=True))]
        buckets(groups,pairs,150,hz)
        for p in pairs[10*hz:]:
            groups['hz'+str(hz)].append(p)
            groups['run'+str(number)+'-'+run['spec']].append(p)
            groups['first-'+min(SIDES,key=lambda k:p[k]['at'])].append(p)
    out=subgroups(groups)
    if name.startswith(('alt','same','image')) and not name.startswith('imageSeq'):
        out['attribution']=attribution269.report(OUT,name)
        assert out['attribution']['groups']['all']['n']==out['all']['before']['n']
    return out

def shared(jobs,methods):
    allrows=defaultdict(list)
    trials={}
    for name in 'concurrent swap sustained normal opposite exit8 loadA loadB rich packed packedflat'.split():
        data=load(name)
        h=host(name)
        assert not data['same'] and data['packed']==name.startswith('packed') and data['load']==name.startswith('load')
        assert data['flags']==(['--expose-gc'] if data['packed'] else [])+['--max-old-space-size=96','--max-semi-space-size=16']
        spec(jobs[name],data['runs'])
        rows=defaultdict(list)
        for idx,(r,reference) in enumerate(zip(data['runs'],read(OLD,name)['runs'],strict=True)):
            hz=r['hz']
            assert r['spec']==reference['spec'] and r['methods']==methods
            assert r['hash']==reference['hash'] and len(r['rows'])==r['accepted']==232*hz
            observations(r)
            chronological(((p['before'],p['after']) for p in r['rows']),hz,r['reverse'])
            for i,pair in enumerate(r['rows']):
                assert pair['i']==i
                assert pair['first']==SIDES[((i+(i//hz if hz%2==0 else 0))&1)^r['reverse']]
                for side in SIDES:
                    t=pair[side]
                    assert h[0]['start']<=t['at']<t['at']+t['pre']/1000+t['elapsed']<=h[-1]['end']
                    assert 0<=t['gc']<=t['elapsed']
            for b in (allrows,rows):buckets(b,r['rows'],r['width'],hz)
            trials[name+'-'+str(idx+1)+'-'+r['spec']]=subgroups({'all':r['rows'][10*hz:]})['all']
            if name in ('concurrent','swap','sustained'):allrows['python'].extend(r['rows'][10*hz:])
        allrows['job-'+name]=rows['all']
    assert len(allrows['all'])==14652 and len(trials)==38 and len(allrows['python'])==1776
    slowest={}
    for side in SIDES:
        r=max(allrows['all'],key=lambda x:x[side]['elapsed'])
        slowest[side]=r
    return dict(groups=subgroups(allrows),trials=trials,slowest=slowest)

def windows(names):
    trials=[]
    expected=list(range(2,99,2))
    for name in names:
        rows=load(name)
        order=['before','after','after','before']
        if name.endswith('reverse') or name=='scores':
            order=['after','before','before','after']
        assert [x['build'] for x in rows]==order
        for r in rows:
            assert r['phasesCaptured']==(name in ('scores','stages'))
            with redirect_stdout(io.StringIO()):
                channel269.check(r)
            assert r['sentSeq']==r['readSeq']==r['handlerSeq']==r['tabSeq']==expected
            assert r['books']==8 and all(r['health'][key]==0 for key in COUNTERS)
            assert r['health']['sequence']==98
            assert all(x['end']<=y['start'] for x,y in zip(r['traceMs'],r['traceMs'][1:]))
            if name=='scores':
                assert all(t['threadMs']>=0 and t['scoreThreadMs']>=0 for t in r['traceMs'])
            trials.append(r)
    return {side:events([r['traceMs'] for r in trials if r['build']==side],False) for side in SIDES}

def events(runs,direct):
    enter,sold=(73,164) if direct else (13,33)
    def duration(t):return t['ms'] if direct else t['end']-t['start']
    def sent(t):return t['inboundMs'] if direct else t['commitToStart']
    def done(t):return t['completeMs'] if direct else t['commitToEnd']
    def saved(t):return t['io'] is not None if direct else t.get('swap',t.get('swapOffset')) is not None
    groups=defaultdict(list)
    for run in runs:
        writes=[t for t in run if saved(t)]
        assert {i for i,t in enumerate(run) if saved(t)}==set(range(0,len(run),5 if direct else 4))|{enter,sold}
        assert writes[0]['seq']==2
        for key,items in [('all',run),('afterFirst',run[1:]),('entry',[run[enter]]),('held',run[enter:sold]),
                          ('sale',[run[sold]]),('post',run[sold+1:]),('first',[run[0]]),('second',[writes[1]]),
                          ('close',[run[-1]]),('writing',writes)]:
            groups[key].extend(items)
    agg={k:dict(work=stats(duration(x) for x in events),
                wait=stats(sent(x) for x in events),done=stats(done(x) for x in events)) for k,events in groups.items()}
    agg['worst']=max(groups['all'],key=done)
    if direct:
        gaps=[(int(y['sentNs'])-int(x['endNs']))/1e6 for run in runs for x,y in zip(run,run[1:])]
    else:
        gaps=[y['commit']-x['end'] for run in runs for x,y in zip(run,run[1:])]
    agg['minimumGap']=min(gaps)
    agg['postedBeforePreviousReturn']=sum(g<0 for g in gaps)
    if direct:
        agg['wallConflict']=sum(t['publisher']>t['lag'] for t in groups['all'])
        agg['drain']=stats(t['producerWaitMs'] for t in groups['all'])
        agg['io']={k:stats(t['io'][k] for t in groups['writing']) for k in ['open','data','close']}
    return agg

def clocks(repeat=False):
    groups=defaultdict(list)
    for name,order in [('clock',SIDES),('clock-reverse',SIDES[::-1])]:
        data=load(('more-' if repeat else '')+name)
        assert tuple(x['build'] for x in data)==order
        inside(('clockAB' if name=='clock' else 'clockBA')+('Second' if repeat else ''),int(data[0]['trace'][0]['sentNs'])/1e6,
               int(data[-1]['trace'][-1]['endNs'])/1e6)
        for r,prev in zip(data,read(OLD,name),strict=True):
            for field in ('build','sent','accepted','fills','streams','journalRows'):
                assert r[field]==prev[field],(name,field)
            assert r['sent']==r['accepted']==len(r['trace'])==211 and r['streams']==8
            assert len(r['fills'])==6 and all(f[1:]==[1,975] for f in r['fills'])
            assert r['health']['sequence']==422 and not any(r['health'][k] for k in COUNTERS)
            assert sum(t['appends'] for t in r['trace'])==33
            assert {i:t['appends'] for i,t in enumerate(r['trace']) if t['appends']}=={
                0:11,73:3,74:1,135:1,136:1,164:3,165:1,210:12}
            ready=end=0
            for i,t in enumerate(r['trace']):
                assert t['seq']==2*(i+1) and t['image'] and t['ms']>0
                assert (t['io'] or {}).get('bytes')==(prev['trace'][i]['io'] or {}).get('bytes')
                s,b,e,w=(int(t[k+'Ns']) for k in ('sent','received','end','ready'))
                assert ready<=s<=b<=e and end<=b and s<=w
                assert (b-s)/1e6==t['inboundMs'] and (e-s)/1e6==t['completeMs'] and (w-s)/1e6==t['producerWaitMs']
                ready,end=w,e
            groups[r['build']].append(r['trace'])
    return {k:events(v,True) for k,v in groups.items()}

def starts():
    for k in launch268.GROUPS:
        d=load(k)
        assert d['hash']==read(OLD,k)['hash'],k
        assert len(d['rows'])==48
        assert d['siblings']==(k.endswith('Match') or k.startswith(('log','reverse')))
        assert d['windows']==('flat' in k.lower()) and d['stderrFile']==k.startswith('log')
        assert set(d['prepMs'])==set(SIDES)
        order=['before','after','after','before']
        if k.startswith('reverse'):order=order[2:]+order[:2]
        assert [x['build'] for x in d['rows']]==order*12
        assert [x['n'] for x in d['rows']]==[i//2 for i in range(48)]
        h=host(k)
        assert all(x['origin']+x['total']<=y['origin'] for x,y in zip(d['rows'],d['rows'][1:]))
        for x in d['rows']:
            assert x['image'] and 0<x['listener']<=x['created']<=x['anchor']
            assert h[0]['start']<=x['origin']<x['origin']+x['total']<=h[-1]['end']
    out=launch268.report(OUT)
    for name in ('arrivalBusy','arrivalQuiet'):
        raw=load(name)
        assert len(raw['rows'])==48
        inside(name,raw['rows'][0]['origin'],raw['rows'][-1]['origin']+raw['rows'][-1]['total'])
        assert arrival269.calculate(raw['rows'])==raw['summary']
        out[name]=raw['summary']
    assert load('arrivalQuiet')['rows'][0]['output']==load('arrivalBusy')['rows'][0]['output']
    return out

def browser_checks(suite):
    """Check individual update and cold-page timing receipts, including both orders."""
    retry=load('browser-repeat-suites')['browserAgain']
    assert retry['exit']==0
    for run in (suite['browser'],retry):
        traces=[json.loads(line.lstrip('.')) for line in run['output'].splitlines()
                if line.lstrip('.').startswith('{"options":')]
        assert [r['options'] for r in traces]==[8,150]
        for r in traces:
            t=r['timing']
            assert t['nowCorrect']==t['sync']==t['firstFrame']==t['count']==40 and t['rollback']==0
    for order,first in [('small',8),('wide',150)]:
        for width in (8,150):
            r=load('frame-'+order+'-'+str(width))
            assert r['width']==width and r['first']==(width==first)
            t=r['timing']
            assert t['nowCorrect']==t['sync']==t['firstFrame']==t['count']==len(t['steps'])==40
            assert t['rollback']==0
            for i,s in enumerate(t['steps']):
                assert s['i']==i and min(s['handler'],s['race'],s['frame'])>=0
                assert abs(s['handler']+s['race']+s['frame']-s['elapsed'])<1e-5
            assert abs(max(s['elapsed'] for s in t['steps'])-t['frameMs'][-1])<0.001

def confirm(timing,jobs):
    assert len(load('reviews'))==10 and all(r['status']=='done' for r in load('reviews').values())
    for name in jobs:
        entry=timing[name]
        assert entry['ended']>entry['started'] and entry['status']=='done',name
    suite=load('suites')
    assert all(r['exit']==0 for r in suite.values())
    assert '589 passed' in suite['testsPY']['output'] and 'skipped' not in suite['testsPY']['output']
    assert '3 passed' in suite['browser']['output'] and 'skipped' not in suite['browser']['output']
    browser_checks(suite)
    js=load('verifiedJS')
    earlier=read(OLD,'verifiedJS')
    assert len(earlier)==92 and set(js)==set(earlier)|{'books269','cache269','wire269','flow269','stocks269','research269','levels269'}
    assert all(v['exit']==0 for v in js.values())
    evidence={}
    for name in set(js)-set(earlier):
        assert js[name]['cmd']==['node','tests/'+name+'.cjs','<control>']
        evidence[name]=json.loads(js[name]['result'])
    books=evidence['books269']
    assert books['steps']==2808 and books['rows']==1110
    assert books['before']['keys']==30968 and books['after']['keys']==1362
    assert books['before']['quotes']==books['after']['quotes']==2112
    assert books['before']['fees']==books['after']['fees']==2254
    flow=evidence['flow269']
    assert flow['before']['tables']==1440 and flow['after']['tables']==180
    assert flow['before']['estimates']==flow['after']['estimates']==1440
    study=evidence['research269']
    assert study['before']['projects']==45460 and study['after']['projects']==39500
    assert sorted(r['observer'] for r in evidence['stocks269'])==[False,True]
    for readings in evidence['stocks269']:
        assert readings['old']['paired']['scales']==19710 and readings['now']['paired']['scales']==9855
    assert json.loads(js['cache269']['result'])['checks']==16
    assert json.loads(js['wire269']['result'])['checks']>=338
    assert json.loads(js['levels269']['result'])['queries']==8763
    assert json.loads(suite['faults']['output'])['failures']==7
    assert json.loads(suite['delay']['output'])['publications']==9
    image=json.loads(suite['cache']['output'])
    config=json.loads(suite['select']['output'])
    assert image['build']==config['build']==load('win')[1]['preparedBeforeClock']['build']
    fingerprints=set()
    for k in ('scores','stages','win','win-reverse','repeat-win','repeat-win-reverse'):
        for r in load(k):
            assert r['preparedBeforeClock']['build']==image['build']
            fingerprints.add(tuple((t['commit'],t['start'],t['end']) for t in r['traceMs']))
    assert len(fingerprints)==24
    for k in ('arrivalBusy','arrivalQuiet'):
        assert all(r['prepared']['build']==image['build'] for r in load(k)['rows'])
    assert read(OUT/'preliminary','arrivalBusy')['rows'][0]['prepared']['build']!=image['build']
    assert image['verifiedRuntime'] and config['image'] and config['prepared']
    assert config['flags']==['--no-lazy','--max-old-space-size=96','--max-semi-space-size=16']
    assert timing['clockAB']['ended']<timing['clockBA']['started']
    assert timing['clockBA']['ended']<timing['clockBASecond']['started']
    assert timing['clockBASecond']['ended']<timing['clockABSecond']['started']
    assert timing['arrivalQuiet']['started']>max(timing[k]['ended'] for k in ('testsPY','testsJS'))
    overlap={}
    for key in ('concurrent','swap','sustained','vwideMatch','vflatMatch','arrivalBusy','scores','stages'):
        a=timing[key]
        overlap[key]={'duration':round(a['ended']-a['started'],2)}
        for other in ('testsPY','testsJS'):
            b=timing[other]
            overlap[key][other]=round(max(0,min(a['ended'],b['ended'])-max(a['started'],b['started'])),2)
    return overlap

def profiles(methods):
    # These process-wide CPU samples include the driver and assertions.
    # Never compare hit counts as if they were seconds of observer work.
    output={}
    for name,digest in zip(('sampleOld','sampleNew'),methods,strict=True):
        data=load(name)
        trace=load(name+'-cpu')
        assert data['same'] and not data['load'] and not data['packed']
        assert data['flags'][0]=='--cpu-prof' and data['flags'][1].startswith('--cpu-prof-dir=')
        assert data['flags'][2:]==['--cpu-prof-interval=750','--max-old-space-size=96','--max-semi-space-size=16']
        run,=data['runs']
        assert run['spec']=='150@5' and run['methods']==[digest,digest]
        assert run['hash']==load('sameIndependent')['runs'][0]['before']['hash']
        assert len(run['rows'])==run['accepted']==1160
        observations(run)
        chronological(((p['before'],p['after']) for p in run['rows']),5,0)
        inside(name,run['rows'][0]['before']['at'],run['rows'][-1]['before']['at'])
        assert trace['samples']>0 and all(type(v) is int and v>=0 for v in trace['selfHits'].values())
        output[name]=dict(samples=trace['samples'],hits=sum(trace['selfHits'].values()))
    return output

def report():
    # Historical input integrity is independent of today's application source.
    seal273.verify(OUT)
    methods=control()
    assert methods[0]!=methods[1]
    jobs={j['name']:j for j in load('jobs')}
    assert len(jobs)==48
    added={j['name']:j for j in load('extra')}
    assert set(added)=={'alt2Reverse','image2Reverse','alt4Reverse','image4Reverse','alt2Control','image5Control',
                        'imageSeq2Reverse','imageSeq5Reverse'}
    for name,job in added.items():
        base=name.removesuffix('Reverse').removesuffix('Control')
        specs=jobs[base]['command'][-2:]
        assert job['command'][-2:]==(specs[::-1] if name.endswith('Reverse') else specs)
    jobs.update(added)
    two={j['name']:j for j in load('pacedRepeat')}
    assert set(two)=={'clockABSecond','clockBASecond'}
    jobs.update(two)
    timings=confirm(load('timing'),jobs)
    alt={k:paired(k,jobs,methods) for k in jobs if k.startswith(('image','alt','iso','same'))}
    assert len(alt)==24
    former=attribution269.report(OLD)
    assert [former['groups']['all'][k]['p99'] for k in SIDES]==[30.9602,34.5609]
    out=dict(methods=methods,overlap=timings,previous=former,profiles=profiles(methods),
             isolated=alt,pressure=shared(jobs,methods),launch=starts(),
             windows=windows(['win','win-reverse']),repeat=windows(['repeat-win-reverse','repeat-win']),
             cpu=windows(['scores']),stage=windows(['stages']),clock=clocks(),clock2=clocks(True))
    total=sum(out[z][k]['all']['done']['n'] for z in ('windows','repeat','cpu','stage','clock','clock2') for k in SIDES)
    assert total==2864
    return out

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Use regular Python with assertions enabled.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save',action='store_true')
    opt=parser.parse_args()
    data=report()
    raw=json.dumps(data,allow_nan=False,indent=1)+'\n'
    assert load('summary')==json.loads(raw)
    if opt.save:
        print('Matching summary already sealed. No files changed.')
    print('Verified previous source, 42 current files, 38 stress trials, 24 independent groups, 384 cold launches, 96 launches including runtime checks and 2,864 paced updates.')
