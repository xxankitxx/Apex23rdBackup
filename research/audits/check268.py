"""Verify stored Doc 268 receipts. No application, tape, shared memory or benchmark launch."""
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
import channel268
import latency_register267
from check260 import stats, sections

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/evidence268'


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
    for path,hashes in json.loads((ROOT/'docs/evidence267/source.json').read_bytes()).items():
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
    filenames=('concurrent','swap','sustained',
               'normal','loadA','loadB','rich','packed','packedflat','exit8','opposite')
    changed=load('concurrent')['runs'][0]['methods']
    orig=json.loads((ROOT/'docs/evidence267/concurrent.json').read_bytes())['runs'][0]
    assert changed[0]==orig['methods'][1] and changed[0]!=changed[1]
    for name in filenames:
        data=load(name)
        assert data['same'] is False
        assert data['load']==(name in ('loadA','loadB'))
        assert data['packed']==(name in ('packed','packedflat'))
        samples=host(name)
        # Prove a hard case did not vanish from a group. Preserve which
        # implementation ran first, including at entry and sale.
        specname=name
        job,=[j for j in load('workloads') if j['name']==specname]
        specs=[w for w in job['command'] if '@' in w]
        assert [x['spec'] for x in data['runs']]==specs, name
        ref=json.loads((ROOT/('docs/evidence267/'+name+'.json')).read_bytes())
        assert [x['spec'] for x in ref['runs']]==specs
        for run in data['runs']:
            label={'loadA':'cpu','loadB':'cpu','concurrent':'python','swap':'python','sustained':'sustained'}.get(name,name)
            hz=run['hz']
            assert run['methods']==changed
            prior,={row['hash'] for row in ref['runs'] if row['spec']==run['spec']}
            assert run['hash']==prior
            if name=='exit8':
                assert run['hash']==load('exit8')['runs'][0]['hash']
            assert run['accepted']==len(run['rows'])==hz*232
            if run['enriched'] and hz==1:
                assert run['hash']==orig['hash']
            target='followup' if label in ('exit8','opposite') else 'pairs'
            counts[target]+=run['accepted']
            for i,row in enumerate(run['rows']):
                assert row['i']==i and row['first'] in ('before','after')
                order=((i+(i//hz if hz%2==0 else 0))&1)^run['reverse']
                assert row['first']==('after' if order else 'before')
                for k in ('before','after'):
                    x=row[k]
                    assert x['elapsed']>0 and x['gc']>=0
                    assert samples[0]['start']<=x['at']<x['at']+x['pre']/1000+x['elapsed']<=samples[-1]['end']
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
            assert row['tabSeq']==row['sentSeq']
            with contextlib.redirect_stdout(io.StringIO()):
                channel268.check(row)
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
          afterFirst=stats(v for r in batch for v in r['handler_ms'][1:]),
          wait=stats(t['commitToStart'] for r in batch for t in r['traceMs']),
          held=stats(v for r in batch for v in r['handler_ms'][13:33]),
          entry=stats(r['handler_ms'][13] for r in batch),
          continuing=stats(v for r in batch for v in r['handler_ms'][14:33]),
          sale=stats(r['handler_ms'][33] for r in batch),
          closing=stats(r['handler_ms'][-1] for r in batch),
          commit=stats(t['commitToEnd'] for r in batch for t in r['traceMs']),
          firstCommit=stats(r['traceMs'][0]['commitToEnd'] for r in batch),
          launch=stats(r['traceMs'][0]['end'] for r in batch),
          send=stats(t for r in batch for t in r['sendMs']))
    return result


def prior():
    result={}
    for name in ('vwideMatch','vflatMatch','vflat','vwide'):
        old=json.loads((ROOT/'docs/evidence267'/(name+'.json')).read_bytes())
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
    for name in ('vflat','vwide','vflatMatch','vwideMatch','logFlat','logWide','reverseFlat','reverseWide'):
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
                assert x['image']==(k=='after')
                assert 0<x['preload']<=x['listener']<=x['created']<=x['state']<x['placed']<=x['state']+x['stateMs']<=x['total']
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
                       continuing=stats(t['ms'] for run in runs for t in run[74:164]),
                       sale=stats(run[164]['ms'] for run in runs),
                       closing=stats(run[-1]['ms'] for run in runs),
                       first=stats(run[0]['ms'] for run in runs),
                       lag=stats(t['lag'] for run in runs for t in run),
                       entry=stats(run[73]['ms'] for run in runs))
    return result



def isolated(names=('isoRich','isoFlat','isoQuiet')):
    result={}
    methods=load('concurrent')['runs'][0]['methods']
    for name in names:
        samples=host(name)
        data=load(name)
        assert data['flags']==['--max-old-space-size=96','--max-semi-space-size=16','--no-lazy']
        job,=[j for j in load('workloads') if j['name']==name]
        assert [r['spec'] for r in data['runs']]==[w for w in job['command'] if '@' in w]
        baseline=load('normal' if name.endswith('Flat') else 'rich')['runs']
        for run in data['runs']:
            hz=run['hz']
            for field in ('accepted','changes','held','ledger','hash','snapshotHash'):
                assert run['before'][field]==run['after'][field]
            for k,build in enumerate(('before','after')):
                arm=run[build]
                assert arm['methods']==[methods[k]]
                assert arm['accepted']==len(arm['rows'])==232*hz
                assert all(r['i']==i and r['elapsed']>0 and r['gc']>=0 and
                           samples[0]['start']<=r['at']<r['at']+r['pre']/1000+r['elapsed']<=samples[-1]['end']
                           for i,r in enumerate(arm['rows']))
                assert run[build]['hash']==next(t['hash'] for t in baseline if t['hz']==hz and t['width']==150)
            left,right=(run[k]['rows'] for k in ('before','after'))
            assert [(v['io'] or {}).get('bytes') for v in left]==[(v['io'] or {}).get('bytes') for v in right]
            if run['reverse']:left,right=right,left
            assert left[-1]['at']+left[-1]['elapsed']<right[0]['at']
        for hz in sorted(set(r['hz'] for r in data['runs'])):
            runs=[r for r in data['runs'] if r['hz']==hz]
            assert sorted(r['reverse'] for r in runs)==[0,1]
            result[name+str(hz)]={k:stats(x['elapsed'] for r in runs for x in r[k]['rows'][10*hz:]) for k in ('before','after')}
    return result


def verify_runs():
    v=load('verifiedJS')
    previous=json.loads((ROOT/'docs/evidence267/verifiedJS.json').read_bytes())
    assert len(previous)==87 and set(v)==set(previous)|{'wire268','flow268','stocks268','books268','research268'}
    assert set(v)==set(load('suites')) and all(x['exit']==0 for x in v.values())
    assert json.loads(v['hooks262']['result'])['identicalFiles']>=10
    ind=load('independent')
    assert set(ind)=={'faultJS','delayJS','journals'} and all(x['exit']==0 for x in ind.values())
    j=json.loads(ind['journals']['output'].splitlines()[-1])
    assert j['states']==211 and len(set(j['entry']))==len(set(j['sale']))==3
    for name in ('pipe','pipe-reverse'):
        for arm in load(name):
            assert all(t['image']==(arm['build']=='after') for t in arm['trace'])
            assert sum(t['appends'] for t in arm['trace'])==j['calls']
            for key,i in [('entry',73),('sale',164)]:
                assert arm['trace'][i]['appends']==len(j[key])
    assert json.loads(ind['faultJS']['output'])['failures']==7
    delayed=json.loads(ind['delayJS']['output'])
    assert delayed['beforeOpenReturned']>0 and delayed['publications']==9 and delayed['readyCount']>=2
    assignments=load('agents')
    assert len(assignments)==20 and all(x['status']=='done' for x in assignments.values())
    receipts=load('python')
    assert all(c['exit']==0 for c in receipts.values())
    assert '543 passed' in receipts['python']['output']
    assert '543 passed' in receipts['postPython']['output']
    assert '46 passed' in receipts['postGuards']['output'] and 'skipped' not in receipts['postGuards']['output']
    rerun=load('rerunJS')
    assert set(rerun)==set(v) and all(c['exit']==0 for c in rerun.values())
    early=json.loads((OUT/'beforeStopGuard'/'sources.json').read_bytes())
    assert {k for k,h in load('sources').items() if h!=early[k]}=={'apex/evidence_recorder.py'}
    assert '6 passed' in receipts['launcherCheck']['output']
    assert '36 passed' in receipts['recovery']['output'] and 'skipped' not in receipts['recovery']['output']
    cache=json.loads(receipts['cache']['output'])
    assert cache['files']>=16 and cache['build']==load('win')[1]['preparedBeforeClock']['build']
    config=json.loads(receipts['select']['output'])
    assert config['image'] and config['version'] and cache['verifiedRuntime'] and cache['builtinBytes']>0
    assert config['build']==cache['build'] and config['prepared']
    assert {'--no-lazy','--max-old-space-size=96','--max-semi-space-size=16'}<=set(config['flags'])
    jobs=load('timing')
    for j in load('workloads'):
        t=jobs[j['monitor']]
        assert t['status']=='done' and t['ended']>t['started']
    assert jobs['isoQuiet']['started']>max(jobs[k]['ended'] for k in ('finalPython','finalJS'))
    assert jobs['isoRich']['started']<jobs['isoRich']['ended']
    for job in ('vflatMatch','vwideMatch','same','isoRich','isoFlat'):
        source=job
        start,end=jobs[source]['started'],jobs[source]['ended']
        overlap={k:round(max(0,min(end,jobs[k]['ended'])-max(start,jobs[k]['started'])),2)
                 for k in ('finalPython','finalJS')}
        print(job,'seconds overlapping regression jobs',overlap)
    for key in ('concurrent','swap','sustained'):
        a,b=jobs['finalPython'],jobs[key]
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
        scratch=Path(d)/'doc267'
        restore(scratch)
        for path,hashes in load('sources').items():
            assert sha(scratch/path)==hashes['before'] and sha(ROOT/path)==hashes['after'],path
    assert verify_runs()
    import tails268, operations268
    tails268.main(args.save)
    operations268.main(args.save)
    import sensitivity268
    sensitivity268.verify(args.save)
    output=dict(**pressure(),isolated=isolated(),windows=windows(('win','win-reverse')),stages=windows(('stages',)),
                cpuTrace=windows(('scores',)),previous=prior(),cold=cold(),stdin=paced_stdin())
    output['repeat']=isolated(('isoRepeat','isoRepeatFlat'))
    assert sum(q['before']['n'] for q in output['repeat'].values())==3552
    output['repeatChannel']=windows(('repeat-win-reverse','repeat-win'))
    import interleave267,phase_diff267
    output['alternating']=interleave267.verify(load,host)
    import supplement268
    output['additional']=supplement268.verify(load,host)
    import launch268
    launches={k:launch268.report(OUT.parent/('evidence'+k)) for k in ('267','268')}
    if args.save:
        (OUT/'launch-analysis.json').write_bytes((json.dumps(launches,indent=1,allow_nan=False)+'\n').encode())
    else:
        assert load('launch-analysis')==launches
    output['sequentialHost']={'previous':interleave267.blocks(ROOT/'docs/evidence267'),
                              'current':interleave267.blocks(OUT)}
    original=phase_diff267.report(ROOT/'docs/evidence267')
    assert original==load('original')
    phase_diff267.verify_summary(original,json.loads((ROOT/'docs/evidence267/summary.json').read_bytes()))
    current=phase_diff267.report(OUT)
    phase_diff267.verify_summary(current,output)
    if args.save:
        (OUT/'current.json').write_bytes((json.dumps(current,indent=1,allow_nan=False)+'\n').encode())
    else:
        assert current==load('current')
    assert sum(t['all']['n'] for t in output['repeatChannel'].values())==392
    for name,source in [('isoRepeat','isoQuiet'),('isoRepeatFlat','isoFlat')]:
        a=load(source)['runs']
        b=load(name)['runs']
        # The populated repeat swaps 1 Hz and 2 Hz within each pair of
        # trials. The 5 Hz repeat swaps the starting arm. Both invert
        # the starting arm at each chronological trial position.
        expected_hz=[r['hz'] for r in reversed(a)]
        assert [(r['hz'],r['reverse']) for r in b]==list(zip(expected_hz,[1-r['reverse'] for r in a]))
    for run in load('scores'):
        for t in run['traceMs']:
            assert t['threadMs']>=0 and t['scoreThreadMs']>=0
    if args.save:
        (OUT/'summary.json').write_bytes((json.dumps(output,indent=1)+'\n').encode())
    else:
        assert load('summary')==output
    rows=latency_register267.verify(OUT,args.save)
    isolatedRows=sum(v['before']['n'] for v in output['isolated'].values())
    assert isolatedRows==4884
    assert sum(v['after']['n'] for v in output['isolated'].values())==isolatedRows
    assert sum(v['before']['placed']['n']+v['after']['placed']['n'] for v in output['cold'].values())==384
    assert sum(output[q][k]['all']['n'] for q in ('windows','cpuTrace','stages','stdin') for k in ('before','after'))==1628
    assert (output['pairs'],output['followup'])==(10672,4640)
    assert sum(output['additional']['transport'][k]['completeMs']['n'] for k in ('before','after')) == 844
    print('Verified',rows,'phase comparisons, Doc 267 reconstruction, current files,',output['pairs'],
          'comparison pairs,',output['followup'],'follow-up pairs and 1,628 + 392 paced publications plus 844 timed with monotonic clocks.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions')
    main()
