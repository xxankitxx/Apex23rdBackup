"""Read saved alternating-worker receipts, without launching workers.

    py -3.13 -B research/audits/attribution269.py docs/evidence268
    py -3.13 -B research/audits/attribution269.py docs/evidence269 alt5 --cutoff 30.9602

Durations are ms except the adjacent fixed-work probes (pre/post in microseconds).
One warm publication pair gets one vote. The default strict cutoff is the pooled
control P99, fixed across arms and subgroups. Stage totals describe paired time
differences in the selected rows. They cannot be added to obtain a P99 change.
Learning is inside books, books inside calculation, and snapshot includes the
encoding, write and commit clocks. GC overlaps are never subtracted.
"""
import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median


SIDES = ('before', 'after')
MAIN = ('parse', 'files', 'calc', 'sample', 'row', 'snapshot')
DETAIL = ('scores', 'books', 'learn', 'record', 'pack', 'serialize', 'write', 'swap')
WRITING = ('sample', 'row', 'snapshot', 'pack', 'serialize', 'write', 'swap')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rank(n, percent):
    """Zero-based nearest rank."""
    return (n * percent - 1) // 100


def stats(values):
    times = sorted(values)
    return {key: times[rank(len(times), p)] for key, p in
            [('p50', 50), ('p95', 95), ('p99', 99), ('max', 100)]}


def clock(row):
    # The monotonic host stamp precedes the fixed-work probe. The resulting
    # interval is approximate (e.g. threadCpuUsage runs before callback timing).
    start = row['at'] + row['pre'] / 1000
    return start, start + row['elapsed']


def host(samples):
    out = {'samples': len(samples), 'power': Counter(r['power'] for r in samples)}
    for k in ('actual_mhz', 'busy_pct', 'queue', 'disk_ms'):
        values = [r[k] for r in samples if r.get(k) is not None]
        out[k] = round(median(values), 4) if values else None
    return out


def phase(i, hz):
    if i < 40 * hz:
        return 'pre'
    if i == 40 * hz:
        return 'buy'
    if i < 130 * hz:
        return 'held'
    return 'sale' if i == 130 * hz else 'post'


def read_pairs(data, trace):
    samples, runs = trace['rows'], data['runs']
    require(trace['status'] == 0 and samples and all(s['end'] > s['start'] for s in samples)
            and all(a['end'] == b['start'] for a, b in zip(samples, samples[1:])),
            'Missing or discontinuous host samples')
    require(runs and {r['reverse'] for r in runs} == {0, 1}
            and len({(r['width'], r['hz'], r['spec'].endswith('r')) for r in runs}) == 1,
            'Expected matching interleaved trials in both orders')
    require(len({(r[s]['hash'], r[s]['snapshotHash']) for r in runs for s in SIDES}) == 1,
            'Ledger or snapshot digest changed')
    previous = samples[0]['start']
    pairs, contexts = [], {}
    for trial, run in enumerate(runs, 1):
        hz = run['hz']
        require(run['interleaved'] and isinstance(hz, int) and hz > 0, 'Invalid trial')
        n = 232 * hz
        for s in SIDES:
            a = run[s]
            require(a['build'] == s and a['spec'] == run['spec']
                    and a['methods'] == runs[0][s]['methods']
                    and a.get('image') == runs[0][s].get('image')
                    and a['accepted'] == len(a['rows']) == n, 'Bad arm or publication count')
            warm = stats(r['elapsed'] for r in a['rows'][10 * hz:])
            require(a['warm']['n'] == 222 * hz and all(a['warm'][k] == v for k, v in warm.items()),
                    f'Trial {trial}, {s} differs from recorded warm summary')
        for k in ('held', 'changes', 'ledger'):
            require(run['before'][k] == run['after'][k], f'Unmatched {k}')
        cold_gc = Counter()
        for i in range(n):
            order = ((i + (i // hz if hz % 2 == 0 else 0)) & 1) ^ run['reverse']
            pair = dict(trial=trial, i=i, first=SIDES[order], phase=phase(i, hz), terminal=i == n-1)
            for s in (SIDES[order], SIDES[1-order]):
                row = run[s]['rows'][i]
                label = f"Trial {trial}, {s}, index {i}"
                require(row['i'] == i and row['at'] >= previous and row['elapsed'] > 0
                        and 0 <= row['gc'] <= row['elapsed'] and row['pre'] >= 0, label)
                start, previous = clock(row)
                require(previous <= samples[-1]['end'], f'{label} outside host trace')
                if i == 10 * hz and s == pair['first']:
                    warm_start = start
                if i < 10 * hz:
                    cold_gc[s] += int(row['gc'] > 0)
                writing = row['io'] is not None
                if writing:
                    require(all(math.isfinite(row['io'][k]) and row['io'][k] >= 0
                                for k in ('open', 'data', 'close')), f'{label} invalid file clocks')
                for key in MAIN + DETAIL:
                    value = row[key]
                    if not writing and key in WRITING:
                        require(value is None, f'{label} unexpected {key}')
                    else:
                        require(value is not None and math.isfinite(value) and value >= 0,
                                f'{label} missing or invalid {key}')
                outside = round(row['elapsed'] - sum(row[k] or 0 for k in MAIN), 4)
                require(outside >= -0.001, f'{label} stage timings exceed elapsed')
                pair[s] = dict(row, outside=outside)
            a, b = (pair[s]['io'] for s in SIDES)
            require((a is None and b is None) or (a and b and a['bytes'] == b['bytes'] > 0),
                    f'Unmatched snapshot at {trial}/{i}')
            if i >= 10 * hz:
                pair['writing'] = a is not None
                pairs.append(pair)
        # Whole samples inside the warm trial, including gaps between calls.
        inside = [s for s in samples if warm_start <= s['start'] and s['end'] <= previous]
        contexts[f'trial{trial}'] = dict(spec=run['spec'], host=host(inside), warmupGcCalls=cold_gc)
    return pairs, contexts


def counts(pairs, cutoff):
    masks = Counter((p['before']['elapsed'] > cutoff, p['after']['elapsed'] > cutoff)
                    for p in pairs)
    shared = masks[True, True]
    old, new = masks[True, False], masks[False, True]
    return dict(cutoff=cutoff, before=old+shared, after=new+shared, beforeOnly=old,
                afterOnly=new, both=shared, neither=masks[False, False], shift=new-old)


def summarize(pairs, cutoff):
    changes = [p['after']['elapsed'] - p['before']['elapsed'] for p in pairs]
    result = dict(n=len(pairs), faster=sum(x < 0 for x in changes),
                  medianDelta=round(median(changes), 5), crossing=counts(pairs, cutoff))
    for side in SIDES:
        arm = [p[side] for p in pairs]
        hits = [r for r in arm if r['elapsed'] > cutoff]
        result[side] = dict(**stats(r['elapsed'] for r in arm),
                            gcCalls=sum(r['gc'] > 0 for r in arm),
                            crossingGc=sum(r['gc'] > 0 for r in hits),
                            largest=Counter(max(MAIN, key=lambda k: r[k] or 0) for r in hits))
    return result


def write_stages(pairs):
    """Timings for the entire set of matched writes, before selecting any tail."""
    result = {}
    for k in MAIN + DETAIL + ('io.open', 'io.data', 'io.close'):
        def duration(row):
            return row['io'][k[3:]] if k.startswith('io.') else row[k]
        a, b = ([duration(p[s]) for p in pairs] for s in SIDES)
        diffs = [y - x for x, y in zip(a, b)]
        result[k] = dict(before=stats(a), after=stats(b), faster=sum(x < 0 for x in diffs),
                         medianDelta=round(median(diffs), 5))
    return result


def exclusive(pairs, side, cutoff):
    """Excess time relative to the matched arm, only for one-sided exceedances."""
    other = 'before' if side == 'after' else 'after'
    rows = [p for p in pairs if p[side]['elapsed'] > cutoff >= p[other]['elapsed']]
    deltas = [{k: round((p[side][k] or 0) - (p[other][k] or 0), 4)
               for k in ('elapsed', 'outside') + MAIN + DETAIL} for p in rows]
    return dict(n=len(rows), largestStage=Counter(max(MAIN, key=lambda k: p[side][k] or 0)
                                                  for p in rows),
                largestIncrease=Counter(max(MAIN, key=d.get) for d in deltas),
                sumDeltaMs={k: round(sum(d[k] for d in deltas), 4) for k in deltas[0]}
                if deltas else {})


def report(folder, name='alt5', cutoff=None):
    folder = Path(folder)
    data = json.loads((folder / (name + '.json')).read_bytes())
    trace = json.loads((folder / ('host-' + name + '.json')).read_bytes())
    pairs, contexts = read_pairs(data, trace)
    at_rank = {s: sorted(pairs, key=lambda p: p[s]['elapsed'])[rank(len(pairs), 99)]
               for s in SIDES}
    if cutoff is None:
        cutoff = at_rank['before']['before']['elapsed']
    require(math.isfinite(cutoff) and cutoff >= 0, 'Invalid cutoff')
    groups = defaultdict(list)
    for p in pairs:
        for key in ('all', f"trial{p['trial']}", p['phase'], p['first'] + 'First',
                    'writing' if p['writing'] else 'noWrite',
                    'withGc' if any(p[s]['gc'] for s in SIDES) else 'noGc'):
            groups[key].append(p)
        if p['terminal']:
            groups['terminal'].append(p)  # Already counted in post, as in Doc 268.
    summary = {k: summarize(v, cutoff) for k, v in groups.items()}
    for k, context in contexts.items():
        summary[k].update(context)
    # Retain both sides for exact ranks, maxima and every strict crossing.
    def details(p):
        around = {}
        for s in SIDES:
            start, end = clock(p[s])
            around[s] = host([h for h in trace['rows'] if h['start'] < end and h['end'] > start])
        return dict(p, overlappingHost=around)
    return dict(name=name, rank=rank(len(pairs), 99)+1, groups=summary,
                writeStages=write_stages(groups['writing']) if groups['writing'] else {},
                atP99={s: details(p) for s, p in at_rank.items()},
                atMax={s: details(max(pairs, key=lambda p: p[s]['elapsed'])) for s in SIDES},
                rankCutoffs={s: counts(pairs, p[s]['elapsed']) for s, p in at_rank.items()},
                exclusive={s: exclusive(pairs, s, cutoff) for s in SIDES},
                crossings=[details(p) for p in pairs if any(p[s]['elapsed'] > cutoff for s in SIDES)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('name', nargs='?', default='alt5')
    parser.add_argument('--cutoff', type=float, help='Fixed comparison threshold in ms')
    args = parser.parse_args()
    print(json.dumps(report(args.folder, args.name, args.cutoff), indent=2, allow_nan=False))
