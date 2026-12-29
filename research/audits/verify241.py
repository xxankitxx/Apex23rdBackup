"""Reconstruct the exact Doc 240 worker from the local patch and verify Doc 241.
Only the saved synthetic test results and aggregate performance measurements are read.
"""
import argparse
from pathlib import Path
import json
import subprocess
from statistics import median
from tempfile import TemporaryDirectory
from verify239 import ROOT, frame, digest, read, stats, FIELDS, BUILD

ART=ROOT/'docs/evidence241'
OLD=ROOT/'docs/evidence240'


def restore(dest):
    dest.mkdir(exist_ok=False)
    changed=read(ART/'sources.json')
    for name in sorted(set(read(ROOT/'docs/evidence237/inputs.json'))|set(changed)|{'apex/static/app.js'}):
        out=dest/name
        out.parent.mkdir(exist_ok=True,parents=True)
        data=(ROOT/name).read_bytes()
        if name in changed:
            assert digest(ROOT/name)==changed[name]['final'],name
            data=data.replace(b'\r\n',b'\n')
        out.write_bytes(data)
    subprocess.run(['git','apply','--no-index','-R',str(ART/'delta.patch')],cwd=dest,check=True)
    for name,r in changed.items():
        out=dest/name
        data=out.read_bytes().replace(b'\r\n',b'\n')
        out.write_bytes(data.replace(b'\n',b'\r\n') if r['beforeCRLF'] else data)
        assert digest(out)==r['before'],name
    import ast
    def engine_methods(folder):
        tree=ast.parse((folder/'apex/engine_main.py').read_bytes())
        eng=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Engine')
        return {n.name:ast.dump(n) for n in eng.body if isinstance(n,ast.FunctionDef)}
    ref,now=engine_methods(dest),engine_methods(ROOT)
    assert ref.keys()==now.keys()
    assert [k for k in ref if ref[k]!=now[k]]==['publish']
    print('Only publish changed among',len(ref),'engine methods')
    return frame(dest)


def original():
    a=[t for n in [1,2] for t in read(OLD/f'alt{n}.json')['trials']]
    for v in BUILD:
        z=[t['times'][:696] for t in a if t['case']=='ten' and t['variant']==v]
        assert len(z)==4
        w=[(median(x[k] for k in range(i-3,i+4) if i!=k),x[i],480+i)
           for x in z for i in range(4,693,4)]
        m=max(w,key=lambda t:t[1])
        assert m[1]==max(map(max,z))
        assert m[1:]==((26.873,796) if v=='before' else (41.251,716))
        print('Doc240',v,m,'rank',1+sum(x[0]>m[0] for x in w),'of',len(w),
              'same input',[x[m[2]-480] for x in z],'over 20',[sum(t>20 for t in x) for x in z])
    return {r['case']:r for r in read(OLD/'ten1.json')['trials'] if r['variant']=='after'}


def test_trials(before):
    ref=original()
    after=frame(ROOT)
    assert all(t['sourceHash']==before for t in ref.values())
    print('Doc 240 and 241 source hashes',before,after)
    def check(t,trace):
        b=ref[t['case']]
        assert t['sourceHash']==(before if t['variant']=='before' else after)
        assert t['profile']==trace and t['flags']==b['flags'] and len(t['times'])==721 and t['warm']==480
        assert t['proof']['checkpoints']==301 and t['proof']['publications']==1201 and t['proof']['gaps']==0
        assert t['tradeCheck']==b['tradeCheck']
        for k in FIELDS:assert t['proof'][k]==b['proof'][k],k
        if t['variant']=='before':assert t['proof']==b['proof']
        if t['tradeCheck']:
            assert stats(t['times'][:696])==t['hold'] and t['firstFlat']==t['times'][696]
        if trace:
            assert len(t['wall'])==721 and t['times']==[x['ms'] for x in t['records']]
            assert [x['i'] for x in t['records']]==list(range(480,1201))
    for label,names,cases in [('independent',['ten1','ten2'],['ten','held','wide','flat']),
                              ('alternating',['alt1','alt2'],['ten','held']),('trace',['probe'],['ten','held'])]:
        trials=[]
        for j,name in enumerate(names):
            r=read(ART/(name+'.json'))
            assert r['generated_only'] and r['matched']==(label!='independent')
            assert r['trace']==(label=='trace')
            order=['after','before','before','after'] if j else ['before','after','after','before']
            planned=[(c,v) for c in cases for v in order]
            assert planned==[(x['case'],x['variant']) for x in r['trials']]
            assert planned==[(x['case'],v) for x in r['intervals'] for v in x['labels']]
            for t in r['trials']:check(t,r['trace'])
            trials+=r['trials']
        for c in cases:
            for v in BUILD:
                ts=[t for t in trials if t['case']==c and t['variant']==v]
                a=[x for t in ts for x in (t['times'][:696] if t['tradeCheck'] else t['times'])]
                print(label,c,v,stats(a),'over20',sum(x>20 for x in a),'first sale',max(t.get('firstFlat',0) for t in ts))
                if c=='ten':print('at 716',[t['times'][236] for t in ts])
    samples=[x for j in r['intervals'] for x in j['samples']]
    print('Trace intervals',len(samples))
    for k in ('actual_mhz','requested_mhz','limit_flags','limit_pct','package0_mw'):
        a=[x[k] for x in samples]
        print(k,min(a),median(a),max(a))
    pairs=[(x,median(t['control']['us'])) for t in trials for x in t['records'][:696]]
    slow=[(x,b) for x,b in pairs if x['ms']>20]
    for label,data in [('held',pairs),('over20',slow)]:
        print(label,len(data),'probe >=1.5x',sum(x['controlUs']>=b*1.5 for x,b in data),
              'GC overlap',sum(x['gc']>0 for x,b in data))
    for name in ['preview','pace']:
        rows=read(ART/(name+'.json'))
        assert len(rows)==20
        for c in ['ten','size','eight','wide','no_tab']:
            a=[r for r in rows if r['case']==c]
            assert [r['build'] for r in a]==['before','after','after','before']
            for r in a:
                assert r['generated_only'] and r['poll'] and r['ready']==(r['build']=='after')
                assert r['sent']==r['seen']==len(r['handler_ms'])==len(r['writeMs'])==len(r['toSendMs'])==len(r['afterReturnMs'])==49
                assert r['books']==8 and r['gaps']==0 and min(r['toSendMs'])>=0
                assert set(r['stages'])>={'before','signal','fill','sale'}
                assert (r['distinctTabStates']>=40 if c!='no_tab' else r['distinctTabStates']==0)
            for v in BUILD:
                ts=[t for t in a if t['build']==v]
                for k in ['toSendMs','handler_ms','afterReturnMs','writeMs']:
                    print(name,c,v,k,stats([x for t in ts for x in t[k][13:33]]))
        print(name,'delivered',sum(r['seen'] for r in rows))
    for c,data in read(ART/'signal.json').items():
        assert set(data)=={'baseline','yielding','direct'}
        for k,a in data.items():
            assert len(a)==1200 and min(a)>=0
            print('signal',c,k,stats(a),sum(x>=3 for x in a))
    arrivals=read(ART/'arrival.json')
    assert [t['build'] for t in arrivals]==['before','after','after','before']
    for r in arrivals:
        assert r['case']=='no_tab' and r['generated_only'] and r['seen']==r['sent']==len(r['handler_ms'])==49
        assert r['gaps']==0 and r['books']==8
        extra=r['control']['extra']
        assert [p[0] for p in extra]==list(range(2,99,2))
        print('first held + controls',r['build'],r['handler_ms'][13],extra[13])
    display=read(ART/'display.json')
    assert set(display)=={'8','10','150'}
    for width,(old,new) in display.items():
        assert len(old)==len(new)==240
        print('display',width,stats(old),stats(new))
    switches=read(ART/'paired.json')
    assert [p['case'] for p in switches]==['ten','ten','wide','wide','flat','flat','held','held']
    for j,pair in enumerate(switches):
        assert [t['variant'] for t in pair['trials']]==(['before','after'] if j%2==0 else ['after','before'])
        for t in pair['trials']:
            refcase=ref[pair['case']]
            assert t['tradeCheck']==refcase['tradeCheck'] and t['flags']==refcase['flags']
            assert len(t['times'])==721 and t['cycles']>0 and t['cpuMs']>0
            assert t['sourceHash']==(before if t['variant']=='before' else after)
            for k in FIELDS:assert t['proof'][k]==refcase['proof'][k]
    for c in ['ten','wide','flat','held']:
        for v in BUILD:
            ts=[t for pair in switches if pair['case']==c for t in pair['trials'] if t['variant']==v]
            a=[x for t in ts for x in t['times'][:721 if c=='flat' else 696]]
            print('single switches',c,v,stats(a),'over20',sum(x>20 for x in a),sum(t['cpuMs'] for t in ts))
    pairs=read(ART/'qos.json')
    assert [p['case'] for p in pairs]==['ten','ten','wide','wide','flat','flat']
    for j,pair in enumerate(pairs):
        assert [t['policy'] for t in pair['trials']]==(['auto','high'] if j%2==0 else ['high','auto'])
        for t in pair['trials']:
            assert t['priority']==16384 and t['effective'][1]&1==int(t['policy']=='high') and t['effective'][2]&1==0
            assert [b[0] for b in t['blocks']]==list(range(0,1200,24))
            q=t['result']
            expected=ref[pair['case']]
            assert q['tradeCheck']==expected['tradeCheck'] and len(q['times'])==721 and q['sourceHash']==after
            assert q['flags']==expected['flags']
            for k in FIELDS:assert q['proof'][k]==expected['proof'][k]
    for c in ['ten','wide','flat']:
        for policy in ['auto','high']:
            a=[x for pair in pairs if pair['case']==c for t in pair['trials'] if t['policy']==policy
               for x in t['result']['times'][:721 if c=='flat' else 696]]
            print('QOS',c,policy,stats(a),'over20',sum(v>20 for v in a))
    assert all(x['execution']=='auto' for x in read(ART/'hostcheck.json')['processes'].values())
    print('Windows observations',[(x['actual_mhz'],x['busy_pct']) for x in read(ART/'hostcheck.json')['samples']])
    suites=(ART/'node.txt').read_text(encoding='utf8').splitlines()
    assert len(suites)==36 and all(x.split()[1]=='0' for x in suites)
    assert "344 passed" in (ART/'pytest.txt').read_text(encoding='utf8')
    for sensor in ('regressionhost','cooledhost'):
        rows=read(ART/(sensor+'.json'))
        print(sensor,[(round(r['actual_mhz']),round(r['busy_pct']),r['ac']) for r in rows])
    assert 'PASS 72' in (ART/'boundary.txt').read_text(encoding='utf8')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference',type=Path,help='Reconstruct Doc 240 in a new directory')
    args=p.parse_args()
    for line in (ART/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        expected,name=line.split('  ',1)
        assert digest(ART/name)==expected,name
    with TemporaryDirectory(prefix='verify241-') as d:
        before=restore(args.reference.resolve() if args.reference else Path(d)/'baseline')
        test_trials(before)
        for name,sha in read(ART/'added.json').items():assert digest(ROOT/name)==sha,name
    print('Verified Doc 241 evidence, Doc 240 reference, generated evidence and checks')
