"""Reconstruct the exact Doc 239 worker from the local patch and verify Doc 240.
Only the saved synthetic test results and aggregate performance measurements are read.
"""
import argparse
from pathlib import Path
import json
import subprocess
from statistics import median
from tempfile import TemporaryDirectory
from verify239 import ROOT, frame, digest, read, stats, FIELDS, BUILD

ART=ROOT/'docs/evidence240'
OLD=ROOT/'docs/evidence239'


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
    return frame(dest)


def original():
    a=[t for n in [1,2] for t in read(OLD/f'burst{n}.json')['trials']]
    for v in BUILD:
        z=[t['times'][:696] for t in a if t['case']=='ten' and t['variant']==v]
        assert len(z)==4
        w=[(median(x[k] for k in range(i-3,i+4) if i!=k),x[i],480+i)
           for x in z for i in range(4,693,4)]
        m=max(w,key=lambda t:t[1])
        assert m[1]==max(map(max,z))
        assert m[1:]==((27.734,484) if v=='before' else (34.19,784))
        print('Doc239',v,m,'rank',1+sum(x[0]>m[0] for x in w),'of',len(w),
              'same input',[x[m[2]-480] for x in z],'over 20',[sum(t>20 for t in x) for x in z])
    return {r['case']:r for r in a if r['variant']=='after'}


def test_trials(before):
    ref=original()
    after=frame(ROOT)
    assert all(t['sourceHash']==before for t in ref.values())
    print('Doc 239 and 240 source hashes',before,after)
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
                if c=='ten':print('at 784',[t['times'][304] for t in ts])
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
    for name in ['encoder','sections']:
        e=read(ART/(name+'.json'))
        assert e['idx']==301 and len(e['sizes'])==174
        assert all(e['proof'][f]==ref['ten']['proof'][f] for f in FIELDS)
        print(name,'sizes at 484, 784, 1004',[e['sizes'][(i-480)//4] for i in (484,784,1004)])
        print('encoders',[stats(a) for a in e['measured']])
    by_index={t['i']:t for t in e['indexed']}
    assert [by_index[i]['bytes'] for i in [484,784,1004]]==[54371,112964,56411]
    assert sum(by_index[484]['bookPulses'])==0 and by_index[784]['bookPulses']==[7]*8
    assert [by_index[i]['analysis']['books'] for i in [484,784]]==[1913,51217]
    probes=[read(ART/f'pulse{i}.json') for i in [1,2]]
    for x in probes:
        assert x['checks']==301 and all(x['proof'][k]==ref['ten']['proof'][k] for k in FIELDS)
    for i in range(3):
        values=sum([x['measured'][i] for x in probes],[])
        assert len(values)==520
        print('event encoding experiment',i,stats(values))


def check_poller():
    poll=read(ART/'pace.json')
    assert len(poll)==20
    for c in ('ten','size','eight','wide','no_tab'):
        active=[r for r in poll if r['case']==c]
        assert [t['build'] for t in active]==['before','after','after','before']
        for x in active:
            assert x['ready']==(x['build']=='after') and x['generated_only'] and x['poll']
            assert x['seen']==x['sent']==len(x['handler_ms'])==len(x['toSendMs'])==49
            assert x['books']==8 and x['gaps']==0 and min(x['toSendMs'])>=0
            assert set(x['stages'])>={'before','signal','fill','sale'}
            assert (x['distinctTabStates']>=40 if c!='no_tab' else x['distinctTabStates']==0)
        for v in BUILD:
            values=[t for t in active if t['build']==v]
            for key in ['toSendMs','handler_ms']:
                print(c,v,key,stats(sum([t[key][13:33] for t in values],[])))
    print('Delivered',sum(t['seen'] for t in poll))
    for v in BUILD:
        rows=[t for t in poll if t['build']==v and t['case']!='no_tab']
        print(v,'all active held',stats(sum([t['toSendMs'][13:33] for t in rows],[])))


def validate():
    assert [x['bands']['below600']['minutes'] for x in read(ART/'host.json')]==[244,224,317,242]
    suites=(ART/'node.txt').read_text(encoding='utf8').splitlines()
    assert len(suites)==34 and all(x.split()[1]=='0' for x in suites)
    assert '297 passed' in (ART/'pytest.txt').read_text(encoding='utf8')
    assert 'PASS 72' in (ART/'boundary.txt').read_text(encoding='utf8')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference',type=Path,help='Reconstruct Doc 239 in a new directory')
    args=p.parse_args()
    for line in (ART/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        expected,name=line.split('  ',1)
        assert digest(ART/name)==expected,name
    with TemporaryDirectory(prefix='verify240-') as d:
        before=restore(args.reference.resolve() if args.reference else Path(d)/'baseline')
        test_trials(before)
        check_poller()
        validate()
    print('Verified Doc 240 reference, generated evidence and checks')
