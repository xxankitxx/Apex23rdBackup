"""Validate Doc 239's saved generated evidence without accessing the market or running the engine."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory

from observer_pairs235 import ROOT, stats

ART=ROOT/'docs/evidence239'
OLD=ROOT/'docs/evidence238'
FIELDS=('inputs','accounts','snapshots','publications','checkpoints','gaps','normalizedFiles')
BUILD=('before','after')


def read(f):
    return json.loads(f.read_bytes())


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def frame(folder):
    h=hashlib.sha256()
    for name in read(ROOT/'docs/evidence237/inputs.json'):
        h.update(name.encode()+b'\0')
        h.update((folder/name).read_bytes())
    return h.hexdigest()


def restore(dest,variant):
    dest.mkdir(exist_ok=False)
    changed=read(ART/'sources.json')
    for name in read(ROOT/'docs/evidence237/inputs.json')+['apex/static/app.js']:
        f=dest/name
        f.parent.mkdir(exist_ok=True,parents=True)
        data=(ROOT/name).read_bytes()
        if name in changed:
            assert digest(ROOT/name)==changed[name]['final'],name
            data=data.replace(b'\r\n',b'\n')
        f.write_bytes(data)
    patch='delta.patch' if variant=='before' else 'intermediate.patch'
    subprocess.run(['git','apply','--no-index','-R',str(ART/patch)],cwd=dest,check=True)
    for name,x in changed.items():
        f=dest/name
        data=f.read_bytes().replace(b'\r\n',b'\n')
        f.write_bytes(data.replace(b'\n',b'\r\n') if x[variant+'CRLF'] else data)
        assert digest(f)==x[variant],name
    return frame(dest)


def explain():
    old=[t for file in ('final1','final2') for t in read(OLD/(file+'.json'))['trials']]
    for v in BUILD:
        samples=[t['times'] for t in old if t['width']==8 and t['testDay']=='2026-12-23' and t['variant']==v]
        assert len(samples)==4
        windows=[(median(a[j] for j in range(i-4,i+5) if j%4),a[i],480+i)
                 for a in samples for i in range(4,len(a)-4,4)]
        nearby,peak,index=max(windows,key=lambda w:w[1])
        assert peak==max(map(max,samples))
        assert (peak,index)==((40.905,720) if v=='before' else (71.968,516))
        print('Doc 238',v,peak,'index',index,'same input',[a[index-480] for a in samples],
              'neighbor median',nearby,'rank',1+sum(w[0]>nearby for w in windows),'of',len(windows))
        print('per-process maxima',[max(a) for a in samples],'slow',[sum(x>20 for x in a) for a in samples],
              'full second >20',sum(x>20 for a in samples for x in a[::4]))
    return {(t['testDay'],t['width']):t for t in old if t['variant']=='after'}


def summary(a):
    return dict(**stats(a),gt20=sum(x>20 for x in a),gt40=sum(x>40 for x in a))


def verify(original,pilot):
    ref=explain()
    final=frame(ROOT)
    assert all(t['sourceHash']==original for t in ref.values())
    print('Original / intermediate / final',original,pilot,final)
    proofs={}
    def check(t,kind):
        case=t['case']
        v=t['variant']
        assert t['sourceHash']==(original if v=='before' else pilot if kind=='trace' else final)
        assert t['warm']==480 and len(t['times'])==721 and t['flags']==next(iter(ref.values()))['flags']
        assert t['width']==dict(ten=10,wide=150).get(case,8)
        assert t['testDay']==('2026-12-23' if case=='flat' else '2026-12-29')
        p=t['proof']
        assert p['publications']==1201 and p['checkpoints']==301 and p['gaps']==0
        master=proofs.setdefault(case,p)
        assert all(master[key]==p[key] for key in FIELDS)
        if case in ('held','ten','wide'):
            assert t['hold']==stats(t['times'][:696]) and t['firstFlat']==t['times'][696]
            assert t['tradeCheck']==dict(stages=['before','signal','fill','sale'],fill=802,decision=2350,sale=2352)
        else:
            prior=ref[(t['testDay'],8)]['proof']
            assert all(prior[k]==p[k] for k in FIELDS)
            assert t['tradeCheck'] is None
            if v=='before':assert prior==p
        assert t['profile']==(kind in ('trace','profile0','tracefinal'))
        if t['profile']:
            assert [r['i'] for r in t['records']]==list(range(480,1201))
            assert [r['ms'] for r in t['records']]==t['times']
            worst=max(t['records'],key=lambda r:r['ms'])
            print(kind,case,v,worst['ms'],worst['i'],'gc',worst['gc'],'thread',worst['threadMs'],
                  'probe us',worst['controlUs'],'median',median(t['control']['us']))
    for kind in ['profile0','trace','tracefinal']:
        trials=read(ART/(kind+'.json'))['trials']
        assert len(trials)==(4 if kind=='profile0' else 8)
        if kind=='tracefinal':
            assert [(t['case'],t['variant']) for t in trials]==[
                (c,v) for c in ['held','ten'] for v in ('after','before','before','after')]
        for t in trials:check(t,kind)
    for name,cases in [('burst',['flat','held','ten','wide','depth']),('pairs',['flat','held'])]:
        runs=[]
        for n in (1,2):
            report=read(ART/(name+str(n)+'.json'))
            assert report['matched']==(name=='pairs') and report['generated_only']
            order=['before','after','after','before'] if n==1 else ['after','before','before','after']
            trials=report['trials']
            assert [(t['case'],t['variant']) for t in trials]==[(c,v) for c in cases for v in order]
            for t in trials:check(t,name)
            runs+=trials
        for c in cases:
            for v in BUILD:
                group=[t for t in runs if t['case']==c and t['variant']==v]
                samples=[t['times'][:696] if t['tradeCheck'] else t['times'] for t in group]
                print(name,c,v,summary(sum(samples,[])),[max(a) for a in samples])
                if group[0]['tradeCheck']:
                    print('all warm max',max(max(t['times']) for t in group),'first sale',max(t['firstFlat'] for t in group))
    polls=read(ART/'poll.json')
    assert len(polls)==12
    for n in (150,10,8):
        same=[t for t in polls if t['width']==n]
        assert [t['build'] for t in same]==['before','after','after','before']
        for t in same:
            assert t['generated_only'] and t['poll'] and t['books']==8 and t['gaps']==0
            assert t['sent']==t['seen']==len(t['handler_ms'])==49
            assert set(t['stages'])>={'before','signal','fill','sale'}
        for v in BUILD:
            timed=[t['handler_ms'] for t in same if t['build']==v]
            print('poll',n,v,summary(sum([x[1:] for x in timed],[])))
            print('hold',n,v,summary(sum([x[13:33] for x in timed],[])),
                  'entry',[x[13] for x in timed],'exit',[x[33] for x in timed],'cold',[x[0] for x in timed])
    for source,key in [('sizepoll','toHandlerMs'),('monopoll','toSendMs')]:
        sized=read(ART/(source+'.json'))
        assert [t['build'] for t in sized]==['before','after','after','before']
        for t in sized:
            assert t['width']==8 and t['generated_only'] and t['poll'] and t['bytes']==137*1024
            assert t['sent']==t['seen']==len(t['handler_ms'])==len(t[key])==49
            assert t['books']==8 and t['gaps']==0 and set(t['stages'])>={'before','signal','fill','sale'}
            if key=='toSendMs':assert min(t[key])>=0
        for v in BUILD:
            rows=[r for r in sized if r['build']==v]
            print(source,v,'held',summary(sum([x['handler_ms'][13:33] for x in rows],[])))
            if key=='toSendMs':print('poll to send',v,stats(sum([x[key][13:33] for x in rows],[])))
    events={x['i']:x for x in read(ART/'points.json')}
    assert all(x['sequence']==2*(i+1) and not x['primaryHeld'] for i,x in events.items())
    assert not events[516]['armed'] and not events[516]['held'] and events[720]['armed']
    component=read(ART/'sampling.json')
    for holding in [False,True]:
        cases=[x for x in component if x['held']==holding]
        assert len(cases)==3
        for v in BUILD:
            values=sum([x[v] for x in cases],[])
            assert len(values)==420
            print('component',holding,v,summary(values))
    assert '268 passed' in (ART/'pytest.txt').read_text(encoding='utf8')
    reports=(ART/'node.txt').read_text(encoding='utf8').splitlines()
    assert len(reports)==32 and all(row.split()[1]=='0' for row in reports)
    results=(ART/'equivalence.txt').read_text(encoding='utf8').splitlines()
    probes=[json.loads(r.split('PASS ',1)[1]) for r in results if 'PASS {"closed":' in r]
    assert sum(x['snapshots'] for x in probes)==136 and len(probes)==3
    assert all(x['after']['reviews']==41 and x['after']['calls']==43 for x in probes)
    assert all(x['before']['retained']==1025 and x['after']['retained']==0 for x in probes if x['closed'])
    browser=json.loads(next(r for r in results if r.startswith('live239 ')).split(' ',1)[1])
    assert browser['cases']==12 and browser['original']['draws']==16 and browser['updated']['draws']==0
    assert 'PASS 72' in (ART/'boundary.txt').read_text(encoding='utf8')
    s=read(ART/'session.json')
    assert len(s['trades'])==2 and len(s['slow'])==35 and sum(r['other'] for r in s['slow'])==35
    assert [t['gapIncrease'] for t in s['trades']]==[0,15]
    assert sum(x['n'] for x in s['delaysMs'].values())==sum(s['sourceBuild'].values())==22541
    assert [z['seq'] for z in s['slow'] if z.get('receivedAs')=='held']==[51222,51576]
    print('Node checks',len(reports))


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,help='Restore the Doc 238 observer and app.js in a new directory')
    args=parser.parse_args()
    for row in (ART/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        expected,file=row.split('  ',1)
        assert digest(ART/file)==expected,file
    with TemporaryDirectory(prefix='verify239-') as tmp:
        old=restore(args.reference.resolve() if args.reference else Path(tmp)/'original','before')
        intermediate=restore(Path(tmp)/'pilot','pilot')
        verify(old,intermediate)
    print('Verified source reconstruction and generated comparisons')
