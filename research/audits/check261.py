"""Verify stored Doc 261 receipts. No application, tape, shared memory or benchmark launch."""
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
import channel261
from check260 import stats, sections

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/evidence261'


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
    for path,hashes in json.loads((ROOT/'docs/evidence260/source.json').read_bytes()).items():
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
    filenames=('same','concurrent','swap','loadedPairs','loadedSame','sustained',
               'normal','loadA','loadB','rich','packed','packedflat')
    changed=load('concurrent')['runs'][0]['methods']
    orig=json.loads((ROOT/'docs/evidence260/concurrent.json').read_bytes())['runs'][0]
    assert changed[0]==orig['methods'][1] and changed[0]!=changed[1]
    for name in filenames:
        data=load(name)
        assert data['same']==(name in ('same','loadedSame'))
        assert data['load']==(name in ('same','loadA','loadB'))
        assert data['packed']==(name in ('loadedPairs','packed','packedflat'))
        samples=host(name)
        for run in data['runs']:
            label={'loadA':'cpu','loadB':'cpu','concurrent':'python','swap':'python'}.get(name,name)
            hz=run['hz']
            assert run['methods']==([changed[0]]*2 if data['same'] else changed)
            assert run['accepted']==len(run['rows'])==hz*232
            if run['enriched'] and hz==1:
                assert run['hash']==orig['hash']
            counts['controls' if data['same'] else 'pairs']+=run['accepted']
            for i,row in enumerate(run['rows']):
                assert row['i']==i and row['first'] in ('before','after')
                for k in ('before','after'):
                    x=row[k]
                    assert x['elapsed']>0 and x['gc']>=0
                    assert samples[0]['start']<=x['at']<x['at']+x['elapsed']<=samples[-1]['end']
            groups[f"{label}-{run['width']}@{hz}"].extend(run['rows'][10*hz:])
    # Keep both time blocks visible as well as the pool of identical
    # input and heap conditions. Count observations only once above.
    groups['pool-150@1']=groups['python-150@1']+groups['sustained-150@1']
    summary={}
    for label,rows in groups.items():
        hz=int(label.split('@')[1])
        assert 2*sum(r['first']=='before' for r in rows)==len(rows)
        peak=max(rows,key=lambda r:r['after']['elapsed'])
        summary[label]=dict(all=sections(rows),held=sections([x for x in rows if 40*hz<=x['i']<130*hz]),
            entry=sections([x for x in rows if x['i']==40*hz]),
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
              if name.endswith('reverse') else ['before','after','after','before'])
        for row in batch:
            assert row['phasesCaptured']==name.startswith('stages')
            with contextlib.redirect_stdout(io.StringIO()):
                channel261.check(row)
        rows.extend(batch)
    result={}
    for k in ('before','after'):
        batch=[r for r in rows if r['build']==k]
        result[k]=dict(tab=sum(len(r['tabSeq']) for r in batch),
          first=stats(r['handler_ms'][0] for r in batch),
          all=stats(v for r in batch for v in r['handler_ms']),
          held=stats(v for r in batch for v in r['handler_ms'][13:33]),
          entry=stats(r['handler_ms'][13] for r in batch),
          commit=stats(t['commitToEnd'] for r in batch for t in r['traceMs']),
          firstCommit=stats(r['traceMs'][0]['commitToEnd'] for r in batch),
          launch=stats(r['traceMs'][0]['end'] for r in batch),
          send=stats(t for r in batch for t in r['sendMs']))
    return result


def cold():
    result={}
    for name in ('flat','wide'):
        v=load(name)
        h=host(name)
        assert v['windows']==(name=='flat') and len(v['hash'])==64
        assert set(v['prepMs'])=={'before','after'} and len(v['rows'])==48
        result[name]={}
        for k in ('before','after'):
            rows=[r for r in v['rows'] if r['build']==k]
            assert len(rows)==24
            for x in rows:
                assert h[0]['start']<=x['origin']<x['origin']+x['total']<=h[-1]['end']
                assert 0<x['preload']<=x['listener']<=x['state']<x['placed']<=x['total']
            result[name][k]={part:stats(x[part] for x in rows) for part in
                       ('first','placed','listener','total','books','scores')}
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
        result[b]=dict(all=stats(t['ms'] for run in runs for t in run),
                       held=stats(t['ms'] for run in runs for t in run[73:164]),
                       first=stats(run[0]['ms'] for run in runs),
                       lag=stats(t['lag'] for run in runs for t in run),
                       entry=stats(run[73]['ms'] for run in runs))
    return result



def verify_runs():
    # The only difference between the first pressure run and final worker
    # is in the exported recorder adapter, outside the internal worker.
    code=(ROOT/'apex/session_evidence.cjs').read_text(encoding='utf8')
    prior=(code[:code.index('// External recorder callers')]+
           'module.exports={identity,main,encoder,recorder,overlap,boundedSnapshot};\n'+
           code[code.index('if(require.main===module)'):])
    assert hashlib.sha256(prior.encode()).hexdigest()=='1acd2055b8beb1c4100dd60f2b5fe8ebc93ff03442e2e5decbde2c884325e124'
    v=load('verifiedJS')
    assert len(v)==46 and all(x['exit']==0 for x in v.values())
    assert v['flow260']['cmd'][-1]=='<doc259>' and 'matched: 464' in v['flow260']['result']
    assert [k for k,x in load('jscheck').items() if x['exit']]==['flow260']
    for c in load('python').values():
        assert c['exit']==0
    jobs=load('timing')
    for key in ('concurrent261','swap261','loadedPairs','loadedSame','sustained'):
        a,b=jobs['py261'],jobs[key]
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
        restore(Path(d)/'doc260')
    assert verify_runs()
    output=dict(**pressure(),windows=windows(('win','win-reverse')),stages=windows(('stages',)),
                cold=cold(),stdin=paced_stdin())
    if args.save:
        (OUT/'summary.json').write_bytes((json.dumps(output,indent=1)+'\n').encode())
    else:
        assert load('summary')==output
    print('Verified Doc 260 reconstruction, current files,',output['pairs'],
          'comparison pairs,',output['controls'],'same-build pairs and 1,432 paced publications.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions')
    main()
