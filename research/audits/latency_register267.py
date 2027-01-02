"""Summarize every phase and adverse result from existing paired measurements.

Reads only aggregate receipts, works with Doc 267. No worker launch.
Run via check267.py to validate per-publication evidence first.
"""
from pathlib import Path
import json
import argparse
from collections import Counter


def cases(results):
    def emit(kind,group,phase,before,after):
        yield (kind,group,phase,before,after)
    for name, record in results['cold'].items():
        # Earlier, rejected prototype. Do not mix it with final builds.
        if not name.startswith(('v','log','single','reverse','direct')):
            continue
        for phase in ('listener','placed','first','finished','books','scores','total'):
            yield from emit('Launch',name,phase,record['before'][phase],record['after'][phase])
    for name, record in results['groups'].items():
        if name.startswith('early'):
            continue
        kind='Control' if name.startswith('same') else 'Paired'
        for phase in ('all','entry','held','sale','closing'):
            yield from emit(kind,name,phase,record[phase]['before'],record[phase]['after'])
    for name,record in {**results['isolated'],**results['repeat']}.items():
        yield from emit('Separate workers',name,'warm',record['before'],record['after'])
    for name in ('stages','cpuTrace','windows','stdin','repeatChannel'):
        if name not in results:
            continue
        record=results[name]
        for phase in ('launch','lag','send','firstCommit','commit','first','second','firstTwo','entry','held','continuing','sale','closing','all'):
            if phase in record['before']:
                yield from emit('Paced',name,phase,record['before'][phase],record['after'][phase])


def register(results):
    rows=[]
    for kind,group,phase,b,a in cases(results):
        if not (0<b['n']==a['n']):
            raise ValueError((kind,group,phase,'bad sample sizes'))
        keys=('p50','p95','p99','max','over20','over40','over100','over200')
        worse=[k for k in keys if a[k]>b[k]]
        rows.append(dict(kind=kind,group=group,phase=phase,n=a['n'],
                         higher=worse,control={k:b[k] for k in keys},candidate={k:a[k] for k in keys}))
    return rows


def table(rows):
    head=['# Latency review by experiment and phase',
        'All timings are elapsed milliseconds. Each cell shows reference → candidate. Higher values are flagged at recorded precision, including differences too small to see after rounding. A higher value warrants review. The comparison alone does not establish statistical significance. The same publication can appear in several phases. Do not add overlapping sample counts.',
        'Counts over 20, 40, 100 and 200 ms follow the existing observer research counters. They are useful for handler durations. Launch time includes spawning a process, so those counts are not a launch target. Small cohorts can have identical p95, p99 and maximum. The JSON includes every count.',
        'The launch timer begins before spawning. Listener means entry to interface creation. Placed measures the atomic replacement. First measures the first state handler. Finished includes returning from that callback since spawn. Total includes shutdown. The firstTwo statistic sums the durations of the two handlers that wrote snapshots.']
    for kind in ('Launch','Paced','Paired','Separate workers'):
        data=[r for r in rows if r['kind']==kind]
        counter=Counter(k for r in data for k in r['higher'])
        head.append('## '+kind)
        head.append(f"Of {len(data)} comparisons, {counter['p95']} have higher p95, {counter['p99']} have higher p99 and {counter['max']} have a higher maximum.")
        if kind=='Separate workers':
            head.append('See timing.json for actual regression job overlap. The isoQuiet comparison ran after both suites. For paced jobs held includes entry, continuing excludes it, sale is the first publication with the closed trade and closing is the final input.')
        out=['| Group | Phase | n per side | p50 | p95 | p99 | Max | Higher |',
             '|---|---|---:|---:|---:|---:|---:|---|']
        for r in data:
            def val(key):
                return f"{r['control'][key]:.2f} → {r['candidate'][key]:.2f}"
            out.append('| '+' | '.join([r['group'],r['phase'],str(r['n']),
                *(val(k) for k in ('p50','p95','p99','max')),', '.join(r['higher']) or '—'])+' |')
        head.append('\n'.join(out))
    return '\n\n'.join(head)+'\n'


def verify(folder,save=False):
    rows=register(json.loads((folder/'summary.json').read_bytes()))
    for name,body in [('all-phases.md',table(rows)),('all-phases.json',json.dumps(rows,indent=1)+'\n')]:
        path=folder/name
        if save:
            path.write_bytes(body.encode('utf8'))
        elif path.read_text(encoding='utf8')!=body:
            raise ValueError('Stale or missing '+name)
    return len(rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,nargs='?',default=Path(__file__).resolve().parents[2]/'docs/evidence267')
    parser.add_argument('--save',action='store_true')
    args=parser.parse_args()
    print(verify(args.folder,args.save),'phase comparisons verified')
