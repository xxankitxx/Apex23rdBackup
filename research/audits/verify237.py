"""Read-only verification of Doc 237. Optional reference reconstruction uses only private copies."""
from pathlib import Path
import argparse
import hashlib
import json
from collections import defaultdict
import subprocess
from tempfile import TemporaryDirectory
from statistics import median
from observer_pairs235 import stats, ROOT

DIR=ROOT/'docs/evidence237'
DOC236=ROOT/'docs/evidence236'


def read(f):
    return json.loads(f.read_bytes())


def lines(f):
    return [json.loads(line) for line in f.read_bytes().decode('utf-8-sig').splitlines()]


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def frame(root):
    sha=hashlib.sha256()
    for path in read(DIR/'inputs.json'):
        sha.update(path.encode()+b'\0')
        sha.update((root/path).read_bytes())
    return sha.hexdigest()


def baseline(folder,expected):
    folder.mkdir(exist_ok=False)
    sources=read(DIR/'sources.json')
    for name in set(read(DIR/'inputs.json')+list(sources)):
        f=folder/name
        f.parent.mkdir(exist_ok=True,parents=True)
        data=(ROOT/name).read_bytes()
        if name in sources:
            assert digest(ROOT/name)==sources[name]['after'],name
            data=data.replace(b'\r\n',b'\n')
        f.write_bytes(data)
    subprocess.run(['git','apply','--no-index','-R',str(DIR/'delta.patch')],cwd=folder,check=True)
    for name,x in sources.items():
        f=folder/name
        data=f.read_bytes().replace(b'\r\n',b'\n')
        f.write_bytes(data.replace(b'\n',b'\r\n') if x['crlf'] else data)
        assert digest(f)==x['before'],name
    assert frame(folder)==expected


def earlier():
    old=[trial for n in ('final1','final2','quiet8','quiet8rev')
         for trial in read(DOC236/(n+'.json'))['trials']
         if trial['width']==8 and trial['testDay']=='2026-12-23']
    for v in ('before','after'):
        rows=[t['times'] for t in old if t['variant']==v]
        windows=[(a[i],median(a[j] for j in range(i-8,i+9) if j%4))
                 for a in rows for i in range(8,len(a)-8,4)]
        print('Doc 236',v,stats([x for a in rows for x in a]),'complete windows',len(windows),
              'neighbor median >3',sum(m>3 for _,m in windows),'over 30 with slow neighbors',
              sum(x>30 and m>3 for x,m in windows),'of',sum(x>30 for x,m in windows))
        j=max(range(721),key=lambda k:max(a[k] for a in rows))
        print('highest index',480+j,'at 1032',[a[1032-480] for a in rows])

def verify():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    for row in (DIR/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        expected,path=row.split('  ',1)
        assert digest(DIR/path)==expected,path
    ref={(t['width'],t['testDay']):t for t in read(DOC236/'final1.json')['trials'] if t['variant']=='after'}
    current=frame(ROOT)
    alltimes=defaultdict(list)
    summaries=defaultdict(list)
    vals=defaultdict(list)
    for file in ['burst1','burst2','eight1','eight2','phases','phases2','standard1','standard2','extra1','extra2','finaltrace']:
        series=read(DIR/(file+'.json'))
        trials=series['trials']
        profile=file.startswith('phases') or file=='finaltrace'
        experiment=file.startswith(('burst','eight','phases'))
        assert len(trials)==(12 if file.startswith(('burst','standard')) else 4)
        for t in trials:
            key=t['width'],t['testDay']
            variant=t['variant']
            before=ref[key]
            assert t['sourceHash']==(before['sourceHash'] if variant=='before' else current)
            assert t['profile']==profile
            assert len(t['times'])==721 and t['warm']==480
            if variant=='before':
                assert t['proof']==before['proof']
            for item in ('inputs','accounts','snapshots','publications','checkpoints','gaps','normalizedFiles'):
                assert t['proof'][item]==before['proof'][item],item
            if profile:
                assert len(t['control']['us'])==721
            cap=8 if experiment and variant=='after' else 16
            assert f'--max-semi-space-size={cap}' in t['flags']
            groups=alltimes[key,variant,profile,experiment]
            groups.extend(t['times'])
            summaries[key,variant,profile,experiment].append(t['peakRSSMiB'])
            if not (profile or experiment) and key==(8,'2026-12-23'):
                for index in (720,1032,1060):
                    vals[variant,index].append(t['times'][index-480])
    for refkey,numbers in alltimes.items():
        key,variant,profile,experiment=refkey
        if profile:
            continue
        assert len(numbers)==(5768 if key==(8,'2026-12-23') else 2884)
        print('8 MiB test' if experiment else 'final',key,variant,stats(numbers),
              '>20',sum(x>20 for x in numbers),'>30',sum(x>30 for x in numbers),
              'max RSS',max(summaries[refkey]))
    for detail,numbers in vals.items():
        print(detail,median(numbers),min(numbers),max(numbers))
    paired=read(DIR/'matched.json')
    assert paired['matched'] and len(paired['trials'])==8
    assert [t['variant'] for t in paired['trials']]==['before','after','after','before',
                                                       'after','before','before','after']
    match={'before':[],'after':[]}
    for t in paired['trials']:
        prior=ref[8,'2026-12-23']
        assert len(t['times'])==721 and not t['profile']
        assert '--max-semi-space-size=16' in t['flags']
        assert t['sourceHash']==(current if t['variant']=='after' else prior['sourceHash'])
        for field in ('inputs','accounts','snapshots','publications','checkpoints','gaps','normalizedFiles'):
            assert t['proof'][field]==prior['proof'][field]
        match[t['variant']].extend(t['times'])
    for label,v in match.items():
        assert stats(v)==paired['summary'][label]
        print('Alternating blocks',label,stats(v))
    for k in ['paced1','finalpoll1','finalpoll2']:
        data=lines(DIR/(k+'.jsonl'))
        assert len(data)==4
        for r in data:
            assert r['sent']==r['seen']==len(r['handler_ms'])==49 and r['gaps']==0 and r['books']==8
            assert set(r['stages'])>={'before','signal','fill','sale'}
            assert '--max-semi-space-size='+('8' if k=='paced1' and r['build']=='after' else '16') in r['flags']
    polls=lines(DIR/'finalpoll1.jsonl')+lines(DIR/'finalpoll2.jsonl')
    for v in ('before','after'):
        part=[r for r in polls if r['build']==v]
        print('Paced',v,'steady',stats([ms for r in part for ms in r['handler_ms'][1:]]),
              'first',[r['handler_ms'][0] for r in part])
    return next(iter(ref.values()))['sourceHash']


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,help='Save a copy of the exact original observer in a NEW directory')
    args=parser.parse_args()
    earlier()
    expected=verify()
    if args.reference:
        baseline(args.reference.resolve(),expected)
    else:
        with TemporaryDirectory(prefix='ref237-') as temp:
            baseline(Path(temp)/'prior',expected)
    print("Verified saved comparisons, source files and reconstruction")
