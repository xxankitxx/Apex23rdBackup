"""Read Doc 258's generated receipts and check the frozen source identity. No market access."""
import hashlib
import json
import math
from pathlib import Path
from statistics import median
from collections import defaultdict
import argparse
import tempfile
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/evidence258'


def load(name):
    return json.loads((OUT / (name + '.json')).read_text(encoding='utf8'))


def digest(path):
    return hashlib.sha256(path.read_text(encoding='utf8').encode()).hexdigest()


def restore(target):
    """Reconstruct changed files from the patch only in a new scratch directory."""
    target.mkdir(parents=True, exist_ok=False)
    for path in [ROOT / 'apex/session_evidence.cjs', *ROOT.glob('apex/static/*.js'),
                 *ROOT.glob('tests/*.cjs')]:
        to = target / path.relative_to(ROOT)
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(path.read_text(encoding='utf8').encode())
    subprocess.run(['git','apply','--no-index','--whitespace=nowarn',str(OUT / 'restore-control.patch')],
                   cwd=target,check=True)
    for k, v in load('source').items():
        assert digest(target / k) == v['before'], k


def summary(values):
    v = sorted(values)
    return [round(v[math.ceil(len(v)*p/100)-1], 3) for p in (50,95,99,100)] + [
        sum(x>k for x in v) for k in (20,40,100,200)]


def paired(file):
    for r in load(file)['runs']:
        records=r['rows']
        assert len(records)==r['accepted']==232*r['hz']
        rows=records[10*r['hz']:]
        delta = [x['after']-x['before'] for x in rows]
        print(file,r['width'],r['hz'],len(rows),'warm frames. Matched median delta',round(median(delta),3))
        for name in ('before','after'):
            elapsed=[x[name] for x in rows]
            assert max(elapsed)==r[name]['max']
            print(' ',name, summary(elapsed))


def slowdown(files):
    # Post-hoc diagnostic. Probe code never runs in the live worker.
    for build in ('before','after'):
        counts=[0,0,0,0]
        for file in files:
            for r in load(file.stem)['runs']:
                w=r['rows'][10*r['hz']:]
                key=build+'Probe'
                normal=median(v[key][0] for v in w)
                for v in w:
                    slow_probe=max(v[key])>=2*normal
                    counts[2*int(v[build]>100)+int(slow_probe)]+=1
        print(build,'normal/slow probe within <=100 ms, then within >100 ms',counts)


def timing(files):
    groups=defaultdict(list)
    for file in files:
        for r in load(file)['runs']:
            assert r['accepted']==len(r['latency'])==232*r['hz']
            assert not any(r[f] for f in ['failures','gaps','skipped','breaks'])
            assert r['marks']==36 and r['qty']==975
            groups[(r['width'],r['hz'],r['enriched'],r['build'])].extend(r['latency'][10*r['hz']:])
    for k,v in sorted(groups.items()):
        print(*k,len(v),summary(v))


def check():
    for k,v in load('source').items():
        assert digest(ROOT/k)==v['after'], k
    print('Synthetic timing values in ms, p50 p95 p99 max, counts >20 >40 >100 >200')
    print('Development diagnostics, prior to order-size fix')
    timing(['wide','reverse'])
    for file in sorted(OUT.glob('matched-*.json')):
        paired(file.stem)
    slowdown(sorted(OUT.glob('matched-*.json')))
    for receipt in sorted(OUT.glob('channel*.json')):
        channels=load(receipt.stem)
        assert len(channels)==4
        for r in channels:
            assert r['sent']==r['seen']==len(r['handler_ms'])==49
            assert r['gaps']==0 and r['books']==8 and r['ready']
            print(r['build'],r['distinctTabStates'],'seen by tab, handler and held metrics',
                  summary(r['handler_ms']),summary(r['handler_ms'][13:33]))
    for file in sorted(OUT.glob('pipe*.json')):
        for row in load(file.stem):
            assert row['sent']==row['accepted']==211 and row['streams']==8
            assert row['health']['sequence']==2*row['sent']
            assert not any(row['health'][k] for k in
                           ('inputRejected','ageRejected','skipped','gaps','failures','snapshotFailures','detailFailures','reordered'))
            print(file.stem,row['build'],row['summary'])
    browser = load('browser')
    assert [x['options'] for x in browser]==[8,150]
    for row in browser:
        t=row['timing']
        assert t['count']==t['nowCorrect']==t['firstFrame']==t['sync']==40 and not t['rollback']
    assert all(x['exit']==0 for x in load('clockchecks').values())
    assert load('python')['ui258']['exit']==0
    print('80 synchronous browser updates and 7 UI checks verified')
    if (OUT/'verified.json').exists():
        js=load('verified')
        assert all(x['exit']==0 for x in js.values())
        print(len(js),'Node checks exited cleanly')
        parity=json.loads(js['parity258']['result'])
        print('Publications, snapshots, ledgers, rows, deliberately injected gaps',
              [sum(r[k] for r in parity) for k in
               ('publications','identicalSnapshots','identicalLedgers','identicalLedgerRows','injectedGaps')])


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--restore',type=Path,help='Keep a copy of the old JavaScript in a NEW folder')
    args=parser.parse_args()
    check()
    if args.restore:
        restore(args.restore.resolve())
    else:
        with tempfile.TemporaryDirectory(prefix='observer-check-') as td:
            restore(Path(td)/'before')
    print('Eight source hashes and the control reconstruction verified.')
