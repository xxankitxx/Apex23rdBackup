"""Reconstruct 2, 4 and 5 Hz timing differences from generated Doc 266/267 receipts.

No observer is launched. Each row keeps the same input on both sides. Independent
heaps and paced trials match by position, without assuming identical host conditions.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import median


ARMS = ('before', 'after')
MAIN = ('parse', 'files', 'calc', 'sample', 'row', 'snapshot')
STAGES = MAIN + ('scores', 'books', 'learn', 'record', 'pack', 'serialize',
                 'append', 'write', 'swap', 'open', 'data', 'close', 'gc')
PRESSURE = ('rich', 'packed', 'packedflat', 'normal', 'opposite',
            'isoRich', 'isoQuiet', 'isoRepeat', 'isoFlat', 'isoRepeatFlat')
EXPECTED = {
    **{name + '-150@2': 888 for name in ('rich', 'packed', 'isoRich', 'isoQuiet', 'isoRepeat')},
    **{name + '-150@5': 2220 for name in ('packedflat', 'isoFlat', 'isoRepeatFlat')},
    **{f'{name}-{width}@5': 1110 for name in ('normal', 'opposite') for width in (8, 150)},
    'windows': 196, 'repeatChannel': 196, 'stages': 98, 'cpuTrace': 98, 'stdin': 422,
}
PACED = dict(windows=('win', 'win-reverse'),
             repeatChannel=('repeat-win-reverse', 'repeat-win'),
             stages=('stages',), cpuTrace=('scores',), stdin=('pipe', 'pipe-reverse'))


def load(folder, name):
    return json.loads((folder / (name + '.json')).read_bytes())


def phase(index, entry, sale):
    if index < entry:
        return 'pre'
    if index == entry:
        return 'entry'
    if index < sale:
        return 'held'
    return 'sale' if index == sale else 'post'


def observation(raw, elapsed, wrote):
    fields = {**raw, **raw.get('phases', {}), **(raw.get('io') or {})}
    return dict(elapsed=round(elapsed, 4), wrote=wrote,
                **{k: round(fields[k], 4) for k in STAGES if fields.get(k) is not None})


def pressure(folder, groups):
    for name in PRESSURE:
        for trial, run in enumerate(load(folder, name)['runs'], 1):
            hz = run['hz']
            if hz == 1:
                continue
            key = f"{name}-{run['width']}@{hz}"
            separate = name.startswith('iso')
            if separate:
                left, right = (run[k]['rows'] for k in ARMS)
                first = ARMS[run['reverse']]
                if run[first]['rows'][-1]['at'] >= run[ARMS[1-run['reverse']]]['rows'][0]['at']:
                    raise ValueError((key, trial, 'unexpected arm order'))
                pairs = [dict(first=first, before=b, after=a)
                         for b, a in zip(left, right, strict=True)]
            else:
                pairs = run['rows']
            if len(pairs) != 232 * hz:
                raise ValueError((key, trial, 'incomplete input'))
            for i, pair in enumerate(pairs):
                if i < 10 * hz:
                    continue
                row = dict(source=name, trial=trial, i=i, first=pair['first'],
                           phase=phase(i, 40 * hz, 130 * hz))
                for side in ARMS:
                    x = pair[side]
                    if (x if separate else pair)['i'] != i or x['gc'] < 0:
                        raise ValueError((key, trial, i, side))
                    row[side] = observation(x, x['elapsed'], x['io'] is not None)
                groups[key].append(row)


def paced(folder, groups):
    for key, names in PACED.items():
        pipe = key == 'stdin'
        count, entry, sale = (211, 148, 330) if pipe else (49, 28, 68)
        for name in names:
            runs = load(folder, name)
            if len(runs) != (2 if pipe else 4):
                raise ValueError((name, 'incomplete trial pairs'))
            for j in range(0, len(runs), 2):
                by_side = {r['build']: r for r in runs[j:j+2]}
                for side in ARMS:
                    trace = by_side[side]['trace' if pipe else 'traceMs']
                    if [t['seq'] for t in trace] != list(range(2, 2 * count + 1, 2)):
                        raise ValueError((name, j, side, 'sequence mismatch'))
                for i in range(count):
                    seq = 2 * (i + 1)
                    row = dict(source=name, trial=j // 2 + 1, seq=seq,
                               first=runs[j]['build'], phase=phase(seq, entry, sale))
                    for side, r in by_side.items():
                        if pipe:
                            t = r['trace'][i]
                            row[side] = observation(t, t['ms'], t['io'] is not None)
                        else:
                            t = r['traceMs'][i]
                            wrote = t['swap' if r['phasesCaptured'] else 'swapOffset'] is not None
                            row[side] = observation(t, r['handler_ms'][i], wrote)
                    groups[key].append(row)


def stats(values):
    v = sorted(values)
    # ceil(p * n) ascending is floor((1-p) * n) + 1 from the end.
    return dict(n=len(v), median=round(median(v), 4), p95=v[-1-len(v)//20],
                p99=v[-1-len(v)//100], max=v[-1], over100=sum(x > 100 for x in v))


def matched(rows, key):
    pairs = [(r['before'][key], r['after'][key]) for r in rows
             if key in r['before'] and key in r['after']]
    if not pairs:
        return None
    before, after = zip(*pairs)
    return dict(before=stats(before), after=stats(after),
                medianDelta=round(median(a-b for b, a in pairs), 4),
                slower=sum(a > b for b, a in pairs))


def stages(rows):
    return {k: m for k in STAGES if (m := matched(rows, k))}


def tail(rows, side):
    ordered = sorted(rows, key=lambda r: r[side]['elapsed'], reverse=True)
    rank = len(rows) // 100 + 1
    cutoff = ordered[rank-1][side]['elapsed']
    selected = [r for r in ordered if r[side]['elapsed'] >= cutoff]
    gc = [r[side]['gc'] for r in selected if 'gc' in r[side]]
    peer = 'after' if side == 'before' else 'before'
    members = [dict(source=r['source'], trial=r['trial'], position=r.get('seq', r.get('i')),
                    ms=r[side]['elapsed'], peerMs=r[peer]['elapsed'], wrote=r[side]['wrote'],
                    gc=r[side].get('gc')) for r in selected]
    dominant = Counter(max(MAIN, key=lambda k: r[side].get(k, 0))
                       for r in selected if 'calc' in r[side])
    return dict(rankFromSlowest=rank, atOrAbove=len(selected),
                writing=sum(r[side]['wrote'] for r in selected),
                firstMover=sum(r['first'] == side for r in selected),
                gcOverlap=sum(v > 0 for v in gc) if gc else None,
                gcTotalMs=round(sum(gc), 4) if gc else None,
                phase=dict(Counter(r['phase'] for r in selected)),
                longestStage=dict(dominant) or None, p99Pair=ordered[rank-1],
                peakPair=ordered[0], members=members, stages=stages(selected))


def summarize(key, rows):
    subsets = defaultdict(list)
    for r in rows:
        if r['before']['wrote'] != r['after']['wrote']:
            raise ValueError((key, r['trial'], 'unmatched writes'))
        if r['first'] not in ARMS or min(r[k]['elapsed'] for k in ARMS) <= 0:
            raise ValueError((key, r['trial'], 'invalid timing'))
        subsets['writing' if r['before']['wrote'] else 'nonwriting'].append(r)
        subsets[r['phase']].append(r)
        subsets[r['first'] + 'First'].append(r)
        subsets[f"{r['source']}#{r['trial']}"].append(r)
        if 'seq' in r:
            subsets['firstState' if r['seq'] == 2 else 'laterStates'].append(r)
            if r['seq'] == (422 if key == 'stdin' else 98):
                subsets['finalState'].append(r)
        elif not (r['before']['gc'] or r['after']['gc']):
            subsets['neitherGC'].append(r)
    all_rows = matched(rows, 'elapsed')
    cutoff = all_rows['before']['p99']
    crossings = Counter(tuple(r[k]['elapsed'] > cutoff for k in ARMS) for r in rows)
    return dict(all=all_rows, subsets={k: matched(v, 'elapsed') for k, v in subsets.items()},
                aboveControlP99=dict(cutoff=cutoff, beforeOnly=crossings[True, False],
                                     afterOnly=crossings[False, True], both=crossings[True, True]),
                stages={k: stages(subsets[k]) for k in ('writing', 'nonwriting')},
                tail={k: tail(rows, k) for k in ARMS})


def report(folder):
    folder = Path(folder)
    groups = defaultdict(list)
    pressure(folder, groups)
    paced(folder, groups)
    counts = {key: len(rows) for key, rows in groups.items()}
    if counts != EXPECTED:
        raise ValueError(('unexpected workload sizes', counts))
    return dict(notes=[
        'Milliseconds. Median delta is the median of after minus before on matched rows.',
        'Pressure uses warm anchor plus state from logical second 10. Paced uses all state handlers.',
        'Trial numbers are one-based within source. Paced trials pair adjacent worker runs.',
        'Member position is the zero-based input index for pressure or the sequence for paced.',
        'First is the first callback in shared pressure or first worker in separate and paced trials.',
        'Held excludes entry. Each subset has its own nearest ranks. Subsets may overlap.',
        'Tails include ties. Tail stage comparisons condition on one arm, which biases deltas.',
        'Each stage uses only pairs recording both values. Missing probes are unavailable.',
        'Scores and books are within calculation. Learning is within books. Stage times can overlap.',
        'Pipe write is the sum of file calls. Other write intervals include checks.',
        'GC is observed overlap only. No per-row GC probe exists in paced receipts.',
        'Order, shared heap, host load and clock changes prevent unique causal attribution.'
    ], groups={k: summarize(k, rows) for k, rows in groups.items()})


def verify_summary(result, summary):
    for key, group in result['groups'].items():
        for side in ARMS:
            if key in PACED:
                old = summary[key][side]['all']
            elif key.startswith('iso'):
                block = 'repeat' if key.startswith('isoRepeat') else 'isolated'
                old = summary[block][key.split('-')[0] + key[-1]][side]
            else:
                old = summary['groups'][key]['all'][side]
            for field in ('n', 'p95', 'p99', 'max', 'over100'):
                if old[field] != group['all'][side][field]:
                    raise ValueError((key, side, field, old[field], group['all'][side][field]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--save', type=Path)
    parser.add_argument('--verify-summary', action='store_true')
    args = parser.parse_args()
    result = report(args.folder)
    if args.verify_summary:
        verify_summary(result, load(args.folder, 'summary'))
    if args.save:
        args.save.write_bytes((json.dumps(result, indent=1, allow_nan=False) + '\n').encode())
    for name, group in result['groups'].items():
        print(name, *(group['all'][k]['p99'] for k in ARMS))
