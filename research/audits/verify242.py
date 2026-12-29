"""Verify Doc 242 against saved generated receipts. Optional private reconstruction, no market."""
import argparse
from statistics import median
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from verify239 import ROOT, frame, digest, read, stats, FIELDS, BUILD

ART=ROOT/'docs/evidence242'
OLD=ROOT/'docs/evidence241'


def restore(dest):
    dest.mkdir(exist_ok=False)
    changed=read(ART/'sources.json')
    fixed=read(ART/'unchanged.json')
    for name,h in fixed.items():
        assert digest(ROOT/name)==h,name
    for name in sorted(set(read(ROOT/'docs/evidence237/inputs.json'))|set(changed)|set(fixed)):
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


def old_peaks():
    pairs=[p for p in read(OLD/'paired.json') if p['case']=='wide']
    for version in BUILD:
        ts=[t['times'][:696] for p in pairs for t in p['trials'] if t['variant']==version]
        assert max((max(v),v.index(max(v))+480) for v in ts)==(
            (29.387,1124) if version=='before' else (35.415,1016))
        v=ts[1]
        neighbours={480+i:median(v[j] for j in range(i-3,i+4) if i!=j) for i in range(4,693,4)}
        print('Doc 241 at 1016',version,[t[536] for t in ts],neighbours[1016],
              median(neighbours.values()),1+sum(x>neighbours[1016] for x in neighbours.values()))
    entries=[t for t in read(OLD/'pace.json') if t['case']=='no_tab' and t['build']=='after']
    assert round(max(t['handler_ms'][13] for t in entries),3)==48.381
    print('Doc 241 first held and commit delay',[(t['handler_ms'][13],t['afterReturnMs'][13]) for t in entries])


def report(name,rows):
    print(name,stats(rows),'over 20 ms',sum(t>20 for t in rows))


def verify(before):
    old_peaks()
    after=frame(ROOT)
    ref={t['case']:t for t in read(OLD/'ten1.json')['trials'] if t['variant']=='after'}
    assert all(t['sourceHash']==before for t in ref.values())
    print('Reference and revised observer',before,after)
    def check(case,t):
        b=ref[case]
        assert len(t['times'])==721 and t['warm']==480
        assert t['tradeCheck']==b['tradeCheck'] and t['flags']==b['flags']
        assert t['sourceHash']==(before if t['variant']=='before' else after)
        if t['variant']=='before':assert t['proof']==b['proof']
        for key in FIELDS:assert t['proof'][key]==b['proof'][key],key
        assert t['proof']['checkpoints']==301 and t['proof']['publications']==1201 and t['proof']['gaps']==0
    combined=read(ART/'paired.json')+read(ART/'flat.json')
    assert [r['case'] for r in combined]==['wide']*2+['ten']*2+['held']*2+['flat']*2
    for i,r in enumerate(combined):
        assert [t['variant'] for t in r['trials']]==list(BUILD)[::1 if i%2==0 else -1]
        for t in r['trials']:check(r['case'],t)
    for case in ('wide','ten','held','flat'):
        for version in BUILD:
            ts=[t for p in combined if p['case']==case for t in p['trials'] if t['variant']==version]
            report('paired '+case+' '+version,[v for t in ts for v in t['times'][:721 if case=='flat' else 696]])
    quiet=read(ART/'quiet.json')
    assert [x['case'] for x in quiet]==['held','held','ten','ten','wide','wide']
    for i,pair in enumerate(quiet):
        assert [t['variant'] for t in pair['trials']]==list(BUILD)[::1 if i%2==0 else -1]
        for t in pair['trials']:check(pair['case'],t)
    for c in ('held','ten','wide'):
        for v in BUILD:
            report('final '+c+' '+v,[x for p in quiet if p['case']==c for t in p['trials']
                                     if t['variant']==v for x in t['times'][:696]])
    placement=read(ART/'placement.json')
    assert [r['case'] for r in placement]==['wide','wide','ten','ten']
    for r in placement:
        assert set(r['workers'])=={'auto','performance','efficient'}
        for t in r['workers'].values():check(r['case'],t)
    for source in ['entry','eager']:
        rows=read(ART/(source+'.json'))
        assert [t['build'] for t in rows]==['before','after','after','before']*12
        for w in (8,10,150):
            group=[t for t in rows if t['width']==w]
            assert len(group)==16
            for r in group:
                assert r['proof']==group[0]['proof']
                assert {'before','signal','fill'}<=set(r['proof']['stages'])
                assert r['elapsed']>0 and 'record' in r['phase'] and 'scores' in r['phase']
                if r['build']=='after':assert 'first held ' in r['report']
        for b in BUILD:report(source+' '+b,[r['elapsed'] for r in rows if r['build']==b])
    a=read(ART/'pace.json')
    assert [t['case'] for t in a]==[c for c in ['no_tab','wide','ten','eight','size'] for _ in range(4)]
    assert [t['build'] for t in a]==['before','after','after','before']*5
    for t in a:
        assert t['ready'] and t['generated_only'] and t['sent']==t['seen']==49 and t['gaps']==0 and t['books']==8
        assert {'before','signal','fill','sale'}<=set(t['stages'])
        assert all(len(t[k])==49 for k in ('writeMs','handler_ms','afterReturnMs','toSendMs'))
        if t['build']=='after':
            log=' '.join(t['work'])
            assert 'first held ' in log and 'peak seq 28 ' in log and 'continuing ' in log
            if t['case']=='wide':assert ' · wide ' in log
    for b in BUILD:
        ts=[r for r in a if r['build']==b]
        print('no tab first held',b,[r['handler_ms'][13] for r in ts if r['case']=='no_tab'])
        for key in ('toSendMs','handler_ms','writeMs'):
            report('held '+key+' '+b,[v for t in ts for v in t[key][13:33]])
        report('entry '+b,[t['handler_ms'][13] for t in ts])
        report('after sale '+b,[v for t in ts for v in t['handler_ms'][33:]])
    extra=read(ART/'arrival.json')
    assert [r['build'] for r in extra]==['after','before','before','after']*2
    for t in extra:
        assert t['seen']==t['sent']==len(t['handler_ms'])==49 and t['books']==8 and t['gaps']==0
        assert t['ready'] and t['generated_only']
        assert [z[0] for z in t['control']['extra']]==list(range(2,99,2))
        print('reversed',t['case'],t['build'],t['handler_ms'][13],t['control']['extra'][13])
    a=read(ART/'load.json')
    assert len(a)==42
    for n in (0,1,2):
        print('load',n,'median MHz, mW, % busy, probe ms',
              [round(median(x[k] for x in a if x['threads']==n),3)
               for k in ('actual_mhz','package0_mw','busy_pct','probe_ms')])
    suites=(ART/'node.txt').read_text(encoding='utf8').splitlines()
    assert len(suites)==43 and all(x.split()[1]=='0' for x in suites)
    assert "344 passed" in (ART/'pytest.txt').read_text(encoding='utf8')
    assert 'PASS 72' in (ART/'boundary.txt').read_text(encoding='utf8')
    trace=read(ART/'probe.json')
    assert trace['trace'] and trace['matched'] and trace['generated_only']
    ts=trace['trials']
    assert [t['case'] for t in ts]==[c for c in ('wide','ten','held') for _ in range(4)]
    assert [t['variant'] for t in ts]==list(BUILD+BUILD[::-1])*3
    for t in ts:
        check(t['case'],t)
        assert t['profile'] and t['times']==[x['ms'] for x in t['records']]
        assert [x['i'] for x in t['records']]==list(range(480,1201))
    for c in ('wide','ten','held'):
        for b in BUILD:
            report('trace '+c+' '+b,[v for t in ts if t['case']==c and t['variant']==b for v in t['times'][:696]])
    rs=[(x,median(t['control']['us'])) for t in ts for x in t['records'][:696]]
    slow=[(x,m) for x,m in rs if x['ms']>20]
    print('Calls, slow control, slow calls, slow calls with slow control, observed GC among slow',
          len(rs),sum(x['controlUs']>=1.5*m for x,m in rs),len(slow),
          sum(x['controlUs']>=1.5*m for x,m in slow),sum(x['gc']>0 for x,m in slow))


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference',type=Path,help='Reconstruct Doc 241 in a new directory')
    args=p.parse_args()
    for line in (ART/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        expected,name=line.split('  ',1)
        assert digest(ART/name)==expected,name
    for name,h in read(ART/'checks.json').items():assert digest(ROOT/name)==h,name
    with TemporaryDirectory(prefix='verify242-') as d:
        before=restore(args.reference.resolve() if args.reference else Path(d)/'baseline')
        verify(before)
    print('Verified Doc 242 generated receipts and Doc 241 reference')
