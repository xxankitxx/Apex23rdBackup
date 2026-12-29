"""Verify Doc 243 against saved generated receipts. Optional private reconstruction, no market."""
import argparse
from math import ceil
from statistics import median
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from verify239 import ROOT, frame, digest, read, stats, FIELDS, BUILD

ART=ROOT/'docs/evidence243'
OLD=ROOT/'docs/evidence242'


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



def show(label,values):
    s=sorted(values)
    print(label,len(s),*(round(v,4) for v in (median(s),s[ceil(.95*len(s))-1],s[ceil(.99*len(s))-1],max(s))),
          'over20',sum(v>20 for v in s))


def old_peaks():
    rows=read(OLD/'entry.json')
    peaks=[max((x for x in rows if x['build']==b),key=lambda x:x['elapsed']) for b in BUILD]
    assert [(r['width'],r['elapsed']) for r in peaks]==[(10,103.4488),(8,119.7666)]
    x,y=peaks
    print('Doc 242 delta',y['elapsed']-x['elapsed'],
          {k:round(y['phase'][k]-x['phase'][k],4) for k in x['phase']})
    return {t['width']:t['proof'] for t in rows if t['build']=='after'}


def cold():
    baseline=old_peaks()
    for file in ['markers','initialMarkers']:
        marks=read(ART/(file+'.json'))
        assert [x['width'] for x in marks]==[8,8,10,10,150,150]
        for x in marks:
            assert x['proof']==baseline[x['width']]
        events=[sum(bool(n) and k=='interpreter' for k,n,ms in x['markers']) for x in marks]
        assert events==[51,23 if file=='markers' else 37]*3
        print(file,'named bytecode compilation events',events)
    for file,n,probe in [('runtime',8,True),('entry',16,False),('diagnostic',12,True),
                         ('final',16,False),('finaldiag',12,True),('pressure',8,True)]:
        data=read(ART/(file+'.json'))
        variants=['normal','simple','one','noMaglev'] if file=='runtime' else list(BUILD)
        assert len(data)==n*len(variants)*3
        for width in [10,150,8]:
            rows=[t for t in data if t['width']==width]
            assert len(rows)==n*len(variants)
            if len(variants)==2:
                assert [x['build'] for x in rows]==['before','after','after','before']*(n//2)
            for r in rows:
                assert r['elapsed']>0 and r['proof']==baseline[width]
                assert {'before','signal','fill'}<=set(r['proof']['stages'])
                assert 'first held ' in r['report'] and 'peak seq 28 ' in r['report']
                assert 'record' in r['phase'] and 'sample' in r['phase']
                if probe:
                    assert [x['seq'] for x in r['dataPoints']]==list(range(2,29,2))
                    assert r['dataPoints'][-1]['ms']==r['elapsed']
                if file in ('final','finaldiag','pressure'):
                    assert r['version']=={'before':'b3db6799ca730a2f51a57a8c',
                                          'after':'083e4562b0d9c41affc26a2e'}[r['build']]
                if file!='runtime':
                    assert r['flags']==['--max-old-space-size=96','--max-semi-space-size=16']
            for v in variants:
                ts=[r for r in rows if r['build']==v]
                assert len(ts)==n
                show(file+' '+str(width)+' '+v,[r['elapsed'] for r in ts])
        for v in variants:
            ts=[r for r in data if r['build']==v]
            show(file+' pooled '+v,[r['elapsed'] for r in ts])
            print('median ms launch through exit',round(median(r['startToExitMs'] for r in ts),3),
                  {k:round(median(r['phase'][k] for r in ts),4) for k in ['scores','record','sample','encode']})
        samples=[x for r in data for x in r.get('host',[])]
        print(file,'Windows MHz',len(samples),round(median(x['actual_mhz'] for x in samples if x['actual_mhz'] is not None),1))


def steady(before):
    after=frame(ROOT)
    ref={x['case']:next(t for t in x['trials'] if t['variant']=='after')
         for name in ['paired','flat'] for x in read(OLD/(name+'.json'))}
    trials=read(ART/'steady.json')
    assert [x['case'] for x in trials]==['held','held','ten','ten','wide','wide','flat','flat']
    for i,x in enumerate(trials):
        assert [t['variant'] for t in x['trials']]==list(BUILD)[::1 if i%2==0 else -1]
        old=ref[x['case']]
        assert old['sourceHash']==before
        for t in x['trials']:
            assert t['sourceHash']==(before if t['variant']=='before' else after)
            assert len(t['times'])==721 and t['warm']==480 and t['flags']==old['flags']
            assert t['tradeCheck']==old['tradeCheck']
            assert t['proof']['publications']==1201 and t['proof']['checkpoints']==301 and t['proof']['gaps']==0
            for key in FIELDS:
                assert t['proof'][key]==old['proof'][key],key
            if t['variant']=='before':assert t['proof']==old['proof']
    for case in ('held','ten','wide','flat','pooled held'):
        for v in BUILD:
            subset=[t for p in trials if (p['case']!='flat' if case=='pooled held' else p['case']==case)
                    for t in p['trials'] if t['variant']==v]
            show(case+' '+v,[x for t in subset for x in t['times'][:721 if case=='flat' else 696]])
    print('Doc 242 and 243 source hashes',before,after)


def host(file):
    samples=[x for row in read(ART/(file+'.json')) for x in row.get('host',[])]
    print(file,'AC',sum(s['ac']=='ac' for s in samples),'of',len(samples))
    for field in ('busy_pct','actual_mhz','package0_mw','limit_pct','limit_flags','queue','available_mb','disk_ms'):
        values=[s[field] for s in samples if s[field] is not None]
        print(field,len(values),*(round(f(values),3) for f in (min,median,max)))


def paced(file,cases):
    trials=read(ART/(file+'.json'))
    assert [r['case'] for r in trials]==[c for c in cases for _ in range(4)]
    assert [r['build'] for r in trials]==['before','after','after','before']*len(cases)
    for r in trials:
        assert r['width']=={'no_tab':10,'ten':10,'wide':150,'size':8,'eight':8}[r['case']]
        assert r['distinctTabStates']==0 if r['case']=='no_tab' else r['distinctTabStates']>=40
        assert r['sent']==r['seen']==49 and r['books']==8 and r['gaps']==0
        assert r['generated_only'] and r['ready'] and {'before','signal','fill','sale'}<=set(r['stages'])
        assert all(len(r[k])==49 for k in ('handler_ms','writeMs','toSendMs','afterReturnMs'))
        assert 'first held ' in ' '.join(r['work'])
    for b in BUILD:
        ts=[r for r in trials if r['build']==b]
        for case in cases:
            rows=[r['handler_ms'] for r in ts if r['case']==case]
            show(file+' '+case+' first '+b,[v[13] for v in rows])
            show(file+' '+case+' held '+b,[x for v in rows for x in v[13:33]])
            show(file+' '+case+' sale '+b,[v[33] for v in rows])
        for k in ('handler_ms','writeMs','toSendMs'):
            show('paced held '+k+' '+b,[v for t in ts for v in t[k][13:33]])
        for i,label in [(0,'startup'),(13,'entry'),(33,'sale')]:
            show('paced '+label+' '+b,[r['handler_ms'][i] for r in ts])
        show('paced after sale '+b,[v for t in ts for v in t['handler_ms'][34:]])

def other_checks():
    lab=read(ART/'lab243_private.json')
    path='apex/forecast_lab/live.py'
    hashes=read(ART/'sources.json')[path]
    for group,k in [('baseline','before'),('updated','final')]:
        x=lab[group]
        assert x['sha256']==hashes[k] and x['source_unchanged'] and x['other_rows_exact']==511
    assert lab['baseline']['price']==102 and lab['baseline']['seq']==3
    assert lab['updated']['ttq'] is None and lab['updated']['recv_ns']==0 and lab['updated']['price']==0
    labtime=read(ART/'labtime.json')
    for b in BUILD:
        assert len(labtime[b])==400 and min(labtime[b])>0
        u=sorted(x/1000 for x in labtime[b])
        print('lab microseconds',b,'median p95 peak',median(u),u[379],u[-1])
    screen=read(ART/'enc1.json')
    assert len(screen)==11 and all(r['medians'][0]<r['medians'][1] for r in screen)
    power=read(ART/'adapter243.json')
    print('Battery',power['fullMwh'],power['designMwh'],power['fullOfDesignPct'],
          'source changes',len(power['sourceChanges']),'matched',len(power['matchedDcPeriods']))
    suites=(ART/'node.txt').read_text(encoding='utf8').splitlines()
    assert len(suites)==49 and all(x.split()[1]=='0' for x in suites)
    assert '351 passed' in (ART/'pytest.txt').read_text(encoding='utf8')
    assert 'PASS 72' in (ART/'boundary.txt').read_text(encoding='utf8')
    outcomes=(ART/'equivalence.txt').read_text(encoding='utf8')
    for line in ('24 generated recorder scenarios, 138 byte-identical detail rows',
                 '128 depth frames, 40 samples', '2400 generated source/account',
                 '1024 readings and 12000 Greek moves and target searches identical to reference'):
        assert line in outcomes,line


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference',type=Path,help='Reconstruct Doc 242 in a new directory')
    args=p.parse_args()
    for line in (ART/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        expected,name=line.split('  ',1)
        assert digest(ART/name)==expected,name
    for name,h in read(ART/'checks.json').items():assert digest(ROOT/name)==h,name
    with TemporaryDirectory(prefix='verify243-') as d:
        before=restore(args.reference.resolve() if args.reference else Path(d)/'baseline')
        cold()
        steady(before)
        for name in ('finaldiag','pressure','pace','recheck'):
            host(name)
        paced('pace',('no_tab','eight','wide','ten','size'))
        paced('recheck',('ten','wide','no_tab'))
        all_trials=read(ART/'pace.json')+read(ART/'recheck.json')
        for b in BUILD:
            timelines=[r['handler_ms'] for r in all_trials if r['build']==b]
            assert len(timelines)==16 and sum(map(len,timelines))==784
            for label,lo,hi in [('post startup',1,49),('entry',13,14),('held',13,33),('sale',33,34)]:
                show('both rounds '+b+' '+label,[v for row in timelines for v in row[lo:hi]])
        other_checks()
    print('Verified Doc 243 generated receipts and Doc 242 reference')
