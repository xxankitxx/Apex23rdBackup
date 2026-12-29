"""Check Doc 238 saved measurements and reconstruct the Doc 237 and intermediate sources.
No access to live data, history, engine or feed. Temporary file operations are private.
"""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory

from observer_pairs235 import ROOT, stats

ART = ROOT / 'docs/evidence238'
OLD = ROOT / 'docs/evidence237'
COMPARE = ('inputs', 'accounts', 'snapshots', 'publications', 'checkpoints', 'gaps', 'normalizedFiles')


def read(f):
    return json.loads(f.read_bytes())


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def frame(folder):
    h=hashlib.sha256()
    for name in read(OLD/'inputs.json'):
        h.update(name.encode()+b'\0')
        h.update((folder/name).read_bytes())
    return h.hexdigest()


def restore(dest, variant):
    dest.mkdir(exist_ok=False)
    changes=read(ART/'sources.json')
    for name in read(OLD/'inputs.json'):
        f=dest/name
        f.parent.mkdir(exist_ok=True,parents=True)
        data=(ROOT/name).read_bytes()
        if name in changes:
            assert digest(ROOT/name)==changes[name]['final'],name
            data=data.replace(b'\r\n',b'\n')
        f.write_bytes(data)
    patch='delta.patch' if variant=='before' else 'intermediate.patch'
    subprocess.run(['git','apply','--no-index','-R',str(ART/patch)],cwd=dest,check=True)
    for name,x in changes.items():
        f=dest/name
        data=f.read_bytes().replace(b'\r\n',b'\n')
        f.write_bytes(data.replace(b'\n',b'\r\n') if x[variant+'CRLF'] else data)
        assert digest(f)==x[variant],name
    return frame(dest)


def explain():
    old=[t for name in ('standard1','standard2')
         for t in read(OLD/(name+'.json'))['trials'] if t['width']==150]
    for v in ('before','after'):
        samples=[t['times'] for t in old if t['variant']==v]
        windows=[(median(a[j] for j in range(i-4,i+5) if j%4),a[i],480+i)
                 for a in samples for i in range(4,len(a)-4,4)]
        nearby,peak,index=max(windows,key=lambda w:w[1])
        print('Doc 237',v,peak,'index',index,'same input',[a[index-480] for a in samples],
              'neighbor median',nearby,'rank',1+sum(w[0]>nearby for w in windows),'of',len(windows))
        print('per-process maxima',[max(a) for a in samples], 'median',median(max(a) for a in samples),
              'over 20',[sum(x>20 for x in a) for a in samples])
        assert (peak,index)==((49.132,832) if v=='before' else (68.832,848))


def show(label, times):
    print(label,stats(times),'above 20',sum(x>20 for x in times),'above 40',sum(x>40 for x in times))


def verify(original,intermediate):
    base=read(OLD/'standard1.json')['trials']
    ref={(t['width'],t['testDay']):t for t in base if t['variant']=='after'}
    assert all(t['sourceHash']==original for t in ref.values())
    final=frame(ROOT)
    print('Hashes in order',original,intermediate,final)
    for stage,names,count,alternating,profile in [
        ('before',['phase0'],2,False,True),
        ('pilot',['phase1'],4,False,True),
        ('pilot',['phase2'],4,True,True),
        ('pilot',['burst1','burst2'],16,False,False),
        ('pilot',['match1','match2'],4,True,False),
        ('final',['final1','final2'],16,False,False),
        ('final',['pairs1','pairs2'],4,True,False),
        ('final',['small1','small2'],4,True,False),
        ('final',['finalphase'],4,True,True),
    ]:
        samples={}
        for ordinal,name in enumerate(names):
            run=read(ART/(name+'.json'))
            assert run['generated_only'] and run['matched']==alternating
            trials=run['trials']
            order=['before','after','after','before'] if not ordinal else ['after','before','before','after']
            assert len(trials)==count
            assert [t['variant'] for t in trials]==(['before']*2 if count==2 else order*(count//4))
            for t in trials:
                v=t['variant']
                hash_before=original if v=='before' else (final if stage=='final' else intermediate)
                assert t['sourceHash']==hash_before and t['profile']==profile
                assert t['warm']==480 and len(t['times'])==721 and t['flags']==base[0]['flags']
                key=(t['width'],t['testDay'])
                assert t['proof']['publications']==1201 and t['proof']['checkpoints']==301 and t['proof']['gaps']==0
                if key not in ref:
                    assert v=='before' and key==(10,'2026-12-23')
                    ref[key]=t
                if v=='before':
                    assert t['proof']==ref[key]['proof']
                for field in COMPARE:
                    assert t['proof'][field]==ref[key]['proof'][field],(name,field)
                if profile:
                    assert [r['i'] for r in t['records']]==list(range(480,1201))
                    assert t['times']==[r['ms'] for r in t['records']]
                    worst=t['slowest'][0]
                    print(name,v,'worst',worst['i'],worst['ms'],'gc',worst['gc'],
                          'probe us',worst['controlUs'],'median',median(t['control']['us']))
                samples.setdefault((key,v),[]).extend(t['times'])
        for key,values in samples.items():
            show((stage,names,key),values)
    polls=read(ART/'poll.json')
    assert len(polls)==12
    for n in (150,10,8):
        same=[t for t in polls if t['width']==n]
        assert [t['build'] for t in same]==['before','after','after','before']
        for t in same:
            assert t['generated_only'] and t['poll'] and t['books']==8 and t['gaps']==0
            assert t['sent']==t['seen']==len(t['handler_ms'])==49
            assert set(t['stages'])>={'before','signal','fill','sale'}
        for v in ('before','after'):
            active=[t for t in same if t['build']==v]
            show(('poll',n,v),[x for t in active for x in t['handler_ms'][1:]])
            show(('held',n,v),[x for t in active for x in t['handler_ms'][13:33]])
            print('first exited state',[t['handler_ms'][33] for t in active])
            print('startup',[t['handler_ms'][0] for t in active])
    points={x['i']:x for x in read(ART/'points.json')}
    assert all(t['sequence']==2*(i+1) for i,t in points.items())
    assert points[720]['armed'] and points[732]['held']
    assert all(points[i]['closed']==1 and not points[i]['held'] for i in [736,832,848])
    for r in read(ART/'retain.json'):
        a,b=r['before'],r['after']
        assert a['log']==b['log'] and a['snapshot']==b['snapshot']
        assert len(a['retained'])==len(b['retained'])==41
        print('retained rows',a['width'],sum(a['retained']),sum(b['retained']))
    assert '268 passed' in (ART/'pytest.txt').read_text(encoding='utf8')
    reports=(ART/'node.txt').read_text(encoding='utf8').splitlines()
    assert len(reports)==29
    assert all(row.split()[1]=='0' for row in reports)
    print('Node checks',len(reports))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,help='Create Doc 237 reference in a new private directory')
    args=parser.parse_args()
    for row in (ART/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        expected,file=row.split('  ',1)
        assert digest(ART/file)==expected,file
    explain()
    with TemporaryDirectory(prefix='verify238-') as tmp:
        old=restore(args.reference.resolve() if args.reference else Path(tmp)/'original','before')
        pilot=restore(Path(tmp)/'pilot','pilot')
        verify(old,pilot)
    print('Verified comparisons and source reconstruction')
