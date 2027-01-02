"""Verify stored Doc 263 receipts. No application, tape, shared memory or benchmark launch."""
import argparse
import contextlib
import hashlib
import io
import json
from collections import defaultdict
from pathlib import Path
import statistics
import subprocess
import tempfile
import channel263
import latency_register263
from check260 import stats, sections

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/evidence263'


def load(name):
    return json.loads((OUT/(name+'.json')).read_bytes())


def sha(p):
    return hashlib.sha256(p.read_text(encoding='utf8').encode()).hexdigest()


def restore(target):
    target.mkdir(parents=True,exist_ok=False)
    for p in [*ROOT.glob('apex/static/*.js'),*ROOT.glob('tests/*.cjs'),
              ROOT/'apex/session_evidence.cjs',ROOT/'apex/evidence_recorder.py',
              ROOT/'apex/observer_prepare.py']:
        dest=target/p.relative_to(ROOT)
        dest.parent.mkdir(exist_ok=True,parents=True)
        dest.write_bytes(p.read_text(encoding='utf8').encode())
    subprocess.run(['git','apply','--no-index','--whitespace=nowarn',str(OUT/'restore-control.patch')],
                   cwd=target,check=True)
    for path,hashes in load('source').items():
        assert sha(target/path)==hashes['before'],path
    for path,hashes in json.loads((ROOT/'docs/evidence262/source.json').read_bytes()).items():
        assert sha(target/path)==hashes['after'],path


def host(name):
    receipt=load('host-'+name)
    assert receipt['status']==0
    h=receipt['rows']
    assert h and all(r['start']<r['end'] for r in h)
    assert all(a['end']==b['start'] for a,b in zip(h,h[1:]))
    return h


def pressure():
    groups=defaultdict(list)
    counts=defaultdict(int)
    filenames=('concurrent','swap','sustained','finalconcurrent','finalswap','finalsustained',
               'normal','loadA','loadB','rich','packed','packedflat','exit8','opposite','sameOld','sameNew')
    changed=load('concurrent')['runs'][0]['methods']
    orig=json.loads((ROOT/'docs/evidence262/finalconcurrent.json').read_bytes())['runs'][0]
    assert changed[0]==orig['methods'][1] and changed[0]!=changed[1]
    for name in filenames:
        data=load(name)
        assert data['same']==name.startswith('same')
        assert data['load']==(name in ('loadA','loadB'))
        assert data['packed']==(name in ('packed','packedflat'))
        samples=host(name)
        # Prove a hard case did not vanish from a group. Preserve which
        # implementation ran first, including at entry and sale.
        specname={'finalconcurrent':'concurrent','finalswap':'swap','finalsustained':'sustained'}.get(name,name)
        job,=[j for j in load('workloads') if j['name']==specname]
        specs=[w for w in job['command'] if '@' in w]
        assert [x['spec'] for x in data['runs']]==specs, name
        for run in data['runs']:
            label={'loadA':'cpu','loadB':'cpu','concurrent':'python','swap':'python','sustained':'sustained',
                   'finalconcurrent':'preRestart','finalswap':'preRestart','finalsustained':'preLong'}.get(name,name)
            hz=run['hz']
            assert run['methods']==([changed[int(name=='sameNew')]]*2 if data['same'] else changed)
            if name in ('exit8','sameOld','sameNew'):
                assert run['hash']==load('exit8')['runs'][0]['hash']
            assert run['accepted']==len(run['rows'])==hz*232
            if run['enriched'] and hz==1:
                assert run['hash']==orig['hash']
            target='preRestart' if label.startswith('pre') else 'followup' if label in ('exit8','opposite') else 'pairs'
            counts['identical' if data['same'] else target]+=run['accepted']
            for i,row in enumerate(run['rows']):
                assert row['i']==i and row['first'] in ('before','after')
                order=((i+(i//hz if hz%2==0 else 0))&1)^run['reverse']
                assert row['first']==('after' if order else 'before')
                for k in ('before','after'):
                    x=row[k]
                    assert x['elapsed']>0 and x['gc']>=0
                    assert samples[0]['start']<=x['at']<x['at']+x['elapsed']<=samples[-1]['end']
            groups[f"{label}-{run['width']}@{hz}"].extend(run['rows'][10*hz:])
    summary={}
    for label,rows in groups.items():
        hz=int(label.split('@')[1])
        assert 2*sum(r['first']=='before' for r in rows)==len(rows)
        peak=max(rows,key=lambda r:r['after']['elapsed'])
        def ordering(i):
            batch=[r for r in rows if r['i']==i*hz]
            a,b=[],[]
            for r in batch:
                x,y=r['before']['elapsed'],r['after']['elapsed']
                a.append(x if r['first']=='before' else y)
                b.append(y if r['first']=='before' else x)
            return dict(first=stats(a),second=stats(b),firstSlower=sum(x>y for x,y in zip(a,b)),
                        newFaster=sum(r['after']['elapsed']<r['before']['elapsed'] for r in batch))
        summary[label]=dict(all=sections(rows),held=sections([x for x in rows if 40*hz<=x['i']<130*hz]),
            entry=sections([x for x in rows if x['i']==40*hz]),
            entryOrder=ordering(40),saleOrder=ordering(130),
            sale=sections([x for x in rows if x['i']==130*hz]),
            closing=sections([x for x in rows if x['i']==232*hz-1]),
            oldPeakIndex=sections([x for x in rows if x['i']==32*hz]),
            slower=sum(r['after']['elapsed']>r['before']['elapsed'] for r in rows),
            medianDifference=round(statistics.median(r['after']['elapsed']-r['before']['elapsed'] for r in rows),4),
            probeUs={k:stats(x[k]['pre'] for x in rows) for k in ('before','after')},
            worstUpdate=peak)
    return dict(groups=summary,**counts)


def windows(names):
    rows=[]
    for name in names:
        batch=load(name)
        assert [r['build'] for r in batch]==(['after','before','before','after']
              if name.endswith('reverse') or name=='scores' else ['before','after','after','before'])
        for row in batch:
            assert row['phasesCaptured']==name.startswith(('stages','scores'))
            with contextlib.redirect_stdout(io.StringIO()):
                channel263.check(row)
        rows.extend(batch)
    result={}
    for k in ('before','after'):
        batch=[r for r in rows if r['build']==k]
        def writes(r):
            return [t for t in r['traceMs'] if (t['swap'] if r['phasesCaptured'] else t['swapOffset']) is not None]
        assert all(len(writes(r))>=2 for r in batch)
        result[k]=dict(tab=sum(len(r['tabSeq']) for r in batch),
          secondSeq=[writes(r)[1]['seq'] for r in batch],
          second=stats(writes(r)[1]['end']-writes(r)[1]['start'] for r in batch),
          firstTwo=stats(writes(r)[1]['end']-writes(r)[1]['start']+r['handler_ms'][0] for r in batch),
          first=stats(r['handler_ms'][0] for r in batch),
          all=stats(v for r in batch for v in r['handler_ms']),
          held=stats(v for r in batch for v in r['handler_ms'][13:33]),
          entry=stats(r['handler_ms'][13] for r in batch),
          commit=stats(t['commitToEnd'] for r in batch for t in r['traceMs']),
          firstCommit=stats(r['traceMs'][0]['commitToEnd'] for r in batch),
          launch=stats(r['traceMs'][0]['end'] for r in batch),
          send=stats(t for r in batch for t in r['sendMs']))
    return result


def prior():
    result={}
    for name in ('vwideMatch','vflatMatch','vflat','vwide'):
        old=json.loads((ROOT/'docs/evidence262'/(name+'.json')).read_bytes())
        assert old['hash']==load(name)['hash']
        result[name]={}
        for build in ('before','after'):
            rows=[r for r in old['rows'] if r['build']==build]
            assert len(rows)==24
            peak=max(rows,key=lambda r:r['placed'])
            other,=[r for r in old['rows'] if r['n']==peak['n'] and r['build']!=build]
            result[name][build]=dict(pair=peak['n'],placed=peak['placed'],other=other['placed'],
                preload=peak['preload'],setup=round(peak['listener']-peak['preload'],4),
                delivery=round(peak['state']-peak['listener'],4),toFile=round(peak['placed']-peak['state'],4))
    return result


def cold():
    result={}
    for name in ('vflat','vwide','vflatMatch','vwideMatch','logFlat','logWide','singleFlat','singleWide','reverseFlat','reverseWide','directFlat','directWide'):
        v=load(name)
        h=host(name)
        assert v['siblings']==(name.endswith('Match') or name.startswith(('log','single','direct','reverse')))
        assert v['stderrFile']==name.startswith('log')
        assert v['windows']==('flat' in name.lower()) and len(v['hash'])==64
        assert set(v['prepMs'])=={'before','after'} and len(v['rows'])==48
        assert v['hash']==load('vflat' if v['windows'] else 'vwide')['hash']
        rows=v['rows']
        order=['before','after','after','before']
        if name.startswith('reverse'):
            order=['after','before','before','after']
        assert [x['build'] for x in rows]==order*12
        if name.startswith(('single','direct','reverse')):
            assert all('monitor_cpu_ms' in q for q in h)
        assert all(r['origin']+r['total']<=t['origin'] for r,t in zip(rows,rows[1:]))
        deltas=[]
        for i in range(0,len(rows),2):
            a,b=sorted(rows[i:i+2],key=lambda r:r['build'],reverse=True)
            assert a['n']==b['n']==i//2
            deltas.append({key:b[key]-a[key] for key in ('preload','listener','placed','first')})
            deltas[-1]['finished']=(b['state']+b['stateMs'])-(a['state']+a['stateMs'])
            deltas[-1]['setup']=deltas[-1]['listener']-deltas[-1]['preload']
        result[name]={'paired':{key:dict(faster=sum(d[key]<0 for d in deltas),
                   median=round(statistics.median(d[key] for d in deltas),4)) for key in deltas[0]}}
        if name.startswith(('single','direct','reverse')):
            result[name]['panelCpuSeconds']=round(sum(x['monitor_cpu_ms'] for x in h)/1000,3)
            result[name]['wallSeconds']=round((h[-1]['end']-h[0]['start'])/1000,3)
        for k in ('before','after'):
            rows=[r for r in v['rows'] if r['build']==k]
            assert len(rows)==24
            for x in rows:
                assert h[0]['start']<=x['origin']<x['origin']+x['total']<=h[-1]['end']
                assert 0<x['preload']<=x['listener']<=x['state']<x['placed']<=x['state']+x['stateMs']<=x['total']
            result[name][k]={part:stats(x[part] for x in rows) for part in
                       ('first','placed','listener','total','books','scores')}
            peak=max(rows,key=lambda x:x['placed'])
            samples=[r for r in h if r['end']>peak['origin'] and r['start']<peak['origin']+peak['placed']]
            speed=[r['actual_mhz'] for r in samples if r['actual_mhz'] is not None]
            result[name][k]['overlapMHz']=speed
            result[name][k]['peakBreakdown']=dict(index=peak['n'],preload=peak['preload'],
                setup=round(peak['listener']-peak['preload'],4),delivery=round(peak['state']-peak['listener'],4),
                toFile=round(peak['placed']-peak['state'],4))
            result[name][k]['finished']=stats(x['state']+x['stateMs'] for x in rows)
    return result


def paced_stdin():
    rows=[]
    for name,order in (('pipe',['before','after']), ('pipe-reverse',['after','before'])):
        trials=load(name)
        assert [r['build'] for r in trials]==order
        for r in trials:
            assert r['sent']==r['accepted']==len(r['trace'])==211
            assert r['streams']==8 and r['health']['sequence']==422
            assert [t['seq'] for t in r['trace']]==list(range(2,423,2))
            assert all(t['ms']>0 for t in r['trace'])
            assert all(r['health'][k]==0 for k in (
                'gaps','skipped','failures','ageRejected','inputRejected','reordered',
                'detailFailures','snapshotFailures','restoreFailures','seqResets'))
            assert r['fills']==[[k,1,975] for k in (
                'A0','B','C','D','apex_edge_base','apex_edge_test')]
            rows.append(r)
    result={}
    for b in ('before','after'):
        runs=[v['trace'] for v in rows if v['build']==b]
        written=[[t for t in run if t['swap']>0] for run in runs]
        assert all(len(w)>=2 and w[0]['seq']==2 for w in written)
        result[b]=dict(secondSeq=[w[1]['seq'] for w in written],second=stats(w[1]['ms'] for w in written),
                       firstTwo=stats(w[0]['ms']+w[1]['ms'] for w in written),
                       all=stats(t['ms'] for run in runs for t in run),
                       held=stats(t['ms'] for run in runs for t in run[73:164]),
                       first=stats(run[0]['ms'] for run in runs),
                       lag=stats(t['lag'] for run in runs for t in run),
                       entry=stats(run[73]['ms'] for run in runs))
    return result



def verify_runs():
    v=load('verifiedJS')
    assert len(v)==58 and all(x['exit']==0 for x in v.values())
    assert json.loads(v['hooks262']['result'])['identicalFiles']>=10
    receipts=load('python')
    assert all(c['exit']==0 for c in receipts.values())
    assert '540 passed' in receipts['python']['output']
    cache=json.loads(receipts['cache']['output'])
    assert cache['files']>=16 and cache['build']==load('win')[1]['preparedBeforeClock']['build']
    jobs=load('timing')
    for key in ('concurrent','swap','sustained'):
        a,b=jobs['python'],jobs[key]
        assert a['started']<b['started']<b['ended']<a['ended']
    return True


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save',action='store_true')
    parser.add_argument('--restore',type=Path)
    args=parser.parse_args()
    for file,hashes in load('source').items():
        assert sha(ROOT/file)==hashes['after'],file
    if args.restore:
        restore(args.restore.resolve())
        return
    with tempfile.TemporaryDirectory() as d:
        scratch=Path(d)/'doc262'
        restore(scratch)
        for path,hashes in load('sources').items():
            assert sha(scratch/path)==hashes['before'] and sha(ROOT/path)==hashes['after'],path
    assert verify_runs()
    for name in ('profile','logprobe','sinkonly'):
        data=load(name)
        assert len(data['rows'])==(48 if name=='sinkonly' else 24)
        assert data['hash']==load('vflat')['hash']
        assert all(any(p[0]=='node:crypto' for p in row['load']) for row in data['rows'])
        host(name)
    output=dict(**pressure(),windows=windows(('win','win-reverse')),stages=windows(('stages',)),
                cpuTrace=windows(('scores',)),previous=prior(),cold=cold(),stdin=paced_stdin())
    for run in load('scores'):
        for t in run['traceMs']:
            assert t['threadMs']>=0 and t['scoreThreadMs']>=0
    if args.save:
        (OUT/'summary.json').write_bytes((json.dumps(output,indent=1)+'\n').encode())
    else:
        assert load('summary')==output
    rows=latency_register263.verify(OUT,args.save)
    assert (output['pairs'],output['followup'],output['identical'],output['preRestart'])==(10672,4640,3712,1856)
    print('Verified',rows,'phase comparisons, Doc 262 reconstruction, current files,',output['pairs'],
          'comparison pairs,',output['followup'],'follow-up pairs,',output['identical'],'same-code pairs,',output['preRestart'],'pre-restart pairs and 1,628 paced publications.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions')
    main()
