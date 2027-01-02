"""Read Doc 259's generated receipts and check the frozen source identity. No market access."""
import hashlib
import json
import math
from pathlib import Path
from collections import defaultdict
import argparse
import tempfile
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/evidence259'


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
        assert digest(target / k) == v['before'], k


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
            group = ('python' if name in ('concurrent','swap') else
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


def paced():
    import channel259
    def verify(name):
        trials=load(name)
        assert [r['build'] for r in trials]==(['after','before','before','after'] if 'reverse' in name else ['before','after','after','before'])
        for r in trials:
            assert r.get('updatedLaunch',False)==(name.startswith('buffered') and r['build']=='after')
            channel259.check(r)
        return trials
    verify('channel')
    data=verify('buffered')+verify('buffered-reverse')
    pipes=load('pipe')+load('pipe-reverse')
    result={}
    for b in ('before','after'):
        col=[r for r in data if r['build']==b]
        p=[r for r in pipes if r['build']==b]
        assert len(p)==2
        for r in p:
            assert r['sent']==r['accepted']==211 and r['streams']==8
            assert [x['seq'] for x in r['trace']]==list(range(2,423,2))
            assert all(r['health'][k]==0 for k in channel259.COUNTERS)
            assert len(r['fills'])==6 and all(f[2]==975 for f in r['fills'])
        result[b]=dict(channel={k:stats(x for r in col for x in r[k]) for k in ('sendMs','handler_ms','toSendMs')},
                       afterFirst=stats(x for r in col for x in r['handler_ms'][1:]),
                       channelHeld=stats(x for r in col for x in r['handler_ms'][13:33]),
                       pipe=stats(x['ms'] for r in p for x in r['trace']),
                       pipeAfterFirst=stats(x['ms'] for r in p for x in r['trace'][1:]),
                       pipeHeld=stats(x['ms'] for r in p for x in r['trace'][73:164]))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore',type=Path,help='Create a fresh scratch directory for the old worker')
    parser.add_argument('--save',action='store_true',help='Write aggregate metrics under evidence259')
    args=parser.parse_args()
    for name,source in load('source').items():
        assert digest(ROOT/name)==source['after'],name
    if args.restore:
        restore(args.restore.resolve())
        return
    with tempfile.TemporaryDirectory() as scratch:
        restore(Path(scratch)/'reference')
    assert len(load('verified'))==37
    for t in ('verified','python'):
        assert all(r['exit']==0 for r in load(t).values())
    cold=load('cold')
    assert len(cold['hash'])==64 and len(cold['rows'])==48
    isolated={}
    for b in ('before','after'):
        rows=[x for x in cold['rows'] if x['build']==b]
        assert len(rows)==24 and all(0<x['first']<=x['total'] for x in rows)
        isolated[b]={k:stats(x[k] for x in rows) for k in ('first','total','scores','books')}
    result=dict(**measurements(),delivery=paced(),cold=isolated)
    if args.save:
        (OUT/'summary.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    else:
        assert result==load('summary')
    print('Verified sources, reverse patch, regression receipts,',result['pairs'],'input pairs and both delivery paths')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
