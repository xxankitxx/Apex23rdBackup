"""Validate the saved measurements and current observer build without a market session."""
from pathlib import Path
import argparse
import json, hashlib, math
import subprocess
import tempfile
from collections import defaultdict

ROOT=Path(__file__).resolve().parents[2]
DIR=ROOT/'docs'/'evidence236'
def rows(name):
    return [json.loads(s) for s in (DIR/name).read_text(encoding='utf-8-sig').splitlines() if s.strip()]

def stats(values):
    a=sorted(values)
    return dict(n=len(a),p50=a[math.ceil(.5*len(a))-1],p95=a[math.ceil(.95*len(a))-1],
                p99=a[math.ceil(.99*len(a))-1],peak=a[-1],over_200_ms=sum(x>=200 for x in a))

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def reference(target):
    """Reconstruct the pre-edit code in a NEW directory with no market files."""
    target.mkdir(exist_ok=False)
    for folder, glob in [('apex/static','*.js'),('apex/static','index.html'),('tests','observer187.cjs')]:
        for src in (ROOT/folder).glob(glob):
            dst=target/folder/src.name
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(src.read_bytes())
    files=json.loads((DIR/'source.json').read_bytes())
    for name in files:
        dst=target/name
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes((ROOT/name).read_bytes().replace(b'\r\n',b'\n'))
    subprocess.run(['git','apply','--no-index','--reverse',str(DIR/'change.patch')],cwd=target,check=True)
    for name,info in files.items():
        dst=target/name
        data=dst.read_bytes().replace(b'\r\n',b'\n')
        if name.startswith('apex/'):
            data=data.replace(b'\n',b'\r\n')
        dst.write_bytes(data)
        assert digest(dst)==info['before'],name

def compare():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    for file,info in json.loads((DIR/'source.json').read_bytes()).items():
        assert digest(ROOT/file)==info['after'],file
    for line in (DIR/'SHA256SUMS').read_text('utf8').splitlines():
        expected,file=line.split('  ',1)
        assert digest(DIR/file)==expected,file
    old=json.loads((ROOT/'docs/evidence235/ordinary.json').read_bytes())
    control={(t['width'],t['testDay']):t for group in old for t in group['trials'] if t['variant']=='current'}
    worker=hashlib.sha256()
    for f in ['apex/session_evidence.cjs',*('apex/static/'+k+'.js' for k in (
        'insight-levels','insight-stocks','insight-flows','insight-model','insight-research','insight-extremes',
        'sr-history','sr-paper','sr-level-books','premium-lab','discovery234','execution234','forward234')),
        'tests/observer187.cjs']:
        worker.update(f.encode()+b'\0')
        worker.update((ROOT/f).read_bytes())
    groups=defaultdict(list)
    proofs={}
    pooled=defaultdict(list)
    for k in ['final1','final2','quiet8','quiet8rev','matched8']:
        result=json.loads((DIR/(k+'.json')).read_bytes())
        full=k.startswith('final')
        assert len(result['trials'])==(12 if full else 4) and result['generated_only']
        for trial in result['trials']:
            key=trial['width'],trial['testDay']
            orig=control[key]
            p=trial['proof']
            for field in ('inputs','accounts','snapshots','publications','checkpoints','gaps'):
                assert p[field]==orig['proof'][field],(field,key)
            assert p['publications']==1201 and p['checkpoints']==301 and p['gaps']==0
            assert trial['profile']==(k=='matched8') and len(trial['times'])==721
            assert proofs.setdefault(key,p['normalizedFiles'])==p['normalizedFiles']
            if trial['variant']=='before':
                assert p['files']==orig['proof']['files'] and trial['sourceHash']==orig['sourceHash']
            else:
                assert trial['variant']=='after' and trial['sourceHash']==worker.hexdigest()
                assert p['files']!=orig['proof']['files']
            if full:
                groups[key,trial['variant']]+=trial['times']
            if key==(8,'2026-12-23') and not trial['profile']:
                pooled[trial['variant']]+=trial['times']
    for label,samples in pooled.items():
        assert len(samples)==5768
        print("Combined eight-option",label,stats(samples))
    assert len(groups)==6
    for key,values in groups.items():
        assert len(values)==2884
        print(*key,stats(values))
        print("    full",stats([v for i,v in enumerate(values) if i%721%4==0]))
        if key[0]==(8,'2026-12-23'):print('    former peak update',values[1068-480::721])
    for width in (8,150):
        pair={r['label']:r for r in rows('fin'+str(width)+'.jsonl')}
        assert set(pair)=={'baseline','updated'}
        trial=pair['updated']
        for label,j in pair.items():
            assert not j['errors'] and j['width']==width
            assert len(j['samples']['timings'])==j['count']==60
            print(width,label,j['tickOnlyDOMms'],j['domMs'],j['frameLatencyMs'])
        assert trial['immediate']==60 and max(trial['samples']['frames'])==1
        assert trial['rapid']['matched']==trial['rapid']['packets']==256
        assert trial['scoreRace']['afterView']=='₹115.00'
        assert trial['closed']['status']=='sold' and trial['recovered']['live']=='live'
        assert trial['reconnect']['live']!='live'
        assert trial['unchanged']['now']=='₹132.00'
    traced=next(j for j in rows('traceFinal150.jsonl') if j['label']=='updated')
    assert traced['trace'] and not traced['rollbacks']
    pipes=rows('pipe.jsonl')
    assert [r['width'] for r in pipes]==[8,150]
    for r in pipes:
        assert r['poll'] and r['sent']==r['seen']==49 and not r['gaps'] and r['books']==8
        assert set(r['stages'])>={'before','signal','fill','sale'}
    paced=rows('paced.jsonl')
    assert [r['build'] for r in paced]==['before','after','after','before']
    for r in paced:
        assert r['sent']==r['seen']==len(r['handler_ms'])==49 and not r['gaps'] and r['books']==8
    for label in ('before','after'):
        print('Paced after first state',label,stats([ms for r in paced if r['build']==label
                                                   for ms in r['handler_ms'][1:]]))
    print('Saved results and current observer digest agree')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,help='Create reference source in a new directory')
    args=parser.parse_args()
    compare()
    if args.reference:
        reference(args.reference.resolve())
    else:
        with tempfile.TemporaryDirectory(prefix='verify236-') as temp:
            reference(Path(temp)/'source')
    print('Reconstructed and verified every baseline patch target')
