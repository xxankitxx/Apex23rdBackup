"""Read Doc 260's generated receipts and check the frozen source identity. No market access."""
import hashlib
import json
import math
from pathlib import Path
from collections import defaultdict
import argparse
import tempfile
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/evidence260'


def load(name):
    return json.loads((OUT / (name + '.json')).read_text(encoding='utf8'))


def digest(path):
    return hashlib.sha256(path.read_text(encoding='utf8').encode()).hexdigest()


def restore(target):
    """Reconstruct changed files from the patch only in a new scratch directory."""
    target.mkdir(parents=True, exist_ok=False)
    for path in [ROOT / 'apex/session_evidence.cjs', ROOT / 'apex/evidence_recorder.py', *ROOT.glob('apex/static/*.js'),
                 *ROOT.glob('tests/*.cjs')]:
        to = target / path.relative_to(ROOT)
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(path.read_text(encoding='utf8').encode())
    subprocess.run(['git','apply','--no-index','--whitespace=nowarn',str(OUT / 'restore-control.patch')],
                   cwd=target,check=True)
    for k, v in load('source').items():
        if v['before'] is None:
            assert not (target/k).exists()
        else:
            assert digest(target/k)==v['before'],k


def stats(values):
    v = sorted(values)
    return dict(n=len(v), **{k:round(v[math.ceil(len(v)*p/100)-1],4)
                             for k,p in [('p50',50),('p95',95),('p99',99),('max',100)]},
                **{'over'+str(k):sum(x>k for x in v) for k in (20,40,100,200)})


def sections(pairs):
    result = {}
    for b in ('before','after'):
        v = [r[b] for r in pairs]
        result[b] = dict(**stats(x['elapsed'] for x in v),
                         overlapN=sum(bool(x['gc']) for x in v),
                         overlapMs=round(sum(x['gc'] for x in v),3))
    return result


def measurements():
    cases = defaultdict(list)
    frames = 0
    for name in ['identical','concurrent','swap','loadA','loadB','normal','depthrun','depthrev','packed','packedflat']:
        raw = load(name)
        assert raw['same'] == (name=='identical')
        assert raw['load'] == (name in ['identical','loadA','loadB'])
        for r in raw['runs']:
            hz = r['hz']
            assert r['accepted'] == len(r['rows']) == hz*232
            assert (r['methods'][0]==r['methods'][1]) == raw['same']
            if not raw['same']:
                frames += r['accepted']
            for i,row in enumerate(r['rows']):
                assert row['i']==i and row['first'] in ('before','after')
                for k in ('before','after'):
                    assert row[k]['elapsed']>0 and 0<=row[k]['gc']<=row[k]['elapsed']+.001
            group = ('identical' if raw['same'] else 'python' if name in ('concurrent','swap') else
                     'cpu' if raw['load'] and not raw['same'] else
                     'rich' if name in ('depthrun','depthrev') else name)
            cases[f"{group}-{r['width']}@{hz}"].append(r)
    result = {}
    for key,runs in cases.items():
        hz = runs[0]['hz']
        pairs = [row for run in runs for row in run['rows'][10*hz:]]
        assert sum(x['first']=='before' for x in pairs)*2==len(pairs)
        result[key] = dict(
            repeats=len(runs), all=sections(pairs),
            inTrade=sections([x for x in pairs if 40*hz<=x['i']<130*hz]),
            beforeClose=sections([x for x in pairs if x['i']<232*hz-1]),
            afterSale=sections([x for x in pairs if 130*hz<=x['i']<232*hz-1]),
            closing=sections([x for x in pairs if x['i']==232*hz-1]))
    return dict(pairs=frames,groups=result)


def startup():
    result={}
    for name in ['windows','primed','idle','rich']:
        raw=load(name)
        assert raw['windows']==(name!='rich')
        assert len(raw['hash'])==64
        result[name]={}
        for b in ['before','after']:
            rows=[x for x in raw['rows'] if x['build']==b]
            assert len(rows)==24 and all(0<x['listener']<=x['anchor']<=x['state']<x['placed']<=x['total'] for x in rows)
            result[name][b]={k:stats(x[k] for x in rows) for k in ('listener','first','placed','total','scores','books')}
    return result


def delivery():
    import channel260
    allruns=[]
    for name in ('final','final-reverse'):
        rows=load(name)
        assert [r['build'] for r in rows]==(['before','after','after','before'] if name=='final' else ['after','before','before','after'])
        for r in rows:
            channel260.check(r)
            assert r['runtime']['eager']==r['runtime']['cache']==(r['build']=='after')
            allruns.append(r)
    result={}
    for b in ('before','after'):
        v=[r for r in allruns if r['build']==b]
        result[b]=dict(first=stats(r['handler_ms'][0] for r in v),
            toReader=stats(r['startupMs']['reader'] for r in v),
            launchToFirst=stats(r['traceMs'][0]['end'] for r in v),
            commitToFirst=stats(r['traceMs'][0]['commitToEnd'] for r in v),
            commitToEnd=stats(t['commitToEnd'] for r in v for t in r['traceMs']),
            commitHeld=stats(t['commitToEnd'] for r in v for t in r['traceMs'][13:33]),
            all=stats(x for r in v for x in r['handler_ms']),
            held=stats(x for r in v for x in r['handler_ms'][13:33]),
            later=stats(x for r in v for x in r['handler_ms'][1:]),
            send=stats(x for r in v for x in r['sendMs']))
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


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore',type=Path,help='Create a new scratch reference')
    parser.add_argument('--save',action='store_true')
    args=parser.parse_args()
    for k,v in load('source').items():
        assert digest(ROOT/k)==v['after'],k
    if args.restore:
        restore(args.restore.resolve())
        return
    with tempfile.TemporaryDirectory() as tmp:
        restore(Path(tmp)/'scratch')
    assert len(load('jscheck'))==41
    for n in ('jscheck','python'):
        assert all(r['exit']==0 for r in load(n).values())
    result=dict(**measurements(),cold=startup(),delivery=delivery(),stdin=paced_stdin())
    if args.save:
        (OUT/'summary.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    else:
        assert load('summary')==result
    print('Verified current sources, reference restoration,',result['pairs'],'paired inputs and 392 Windows + 844 Node paced deliveries')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions')
    main()
