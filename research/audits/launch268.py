"""Read stored worker launch receipts. Usage: python launch268.py docs/evidence267 [vflat vwide ...]

All launch clocks are in ms from the parent spawn origin, excluding cache preparation.
The first four intervals partition placement. ToAnchor starts at the call to
createInterface, before the original implementation runs. Scores and books are
nested diagnostics. Percentiles use nearest ranks, paired medians use midpoints.
Host statistics use unweighted samples overlapping the stated interval. They describe
the whole machine. Differences are after minus before within the same group and n.
"""
import argparse
import json
import math
from collections import Counter
from pathlib import Path
from statistics import median

GROUPS = 'vflat vwide vflatMatch vwideMatch logFlat logWide reverseFlat reverseWide'.split()
PARTS = ('preload', 'setup', 'delivery', 'toFile')
SIDES = ('before', 'after')


def phases(row):
    end = row['state'] + row['stateMs']
    if not (0 < row['preload'] <= row['listener'] <= row['anchor'] <= row['state']
            < row['placed'] <= end <= row['total']):
        raise ValueError(f"Invalid launch clocks for {row['build']} #{row['n']}")
    values = dict(preload=row['preload'], setup=row['listener'] - row['preload'],
                  delivery=row['state'] - row['listener'], toFile=row['placed'] - row['state'],
                  toAnchor=row['anchor'] - row['listener'], anchorMs=row['anchorMs'],
                  listener=row['listener'], state=row['state'], placed=row['placed'],
                  stateMs=row['stateMs'], scores=row['scores'], books=row['books'],
                  record=row['record'], finished=end, total=row['total'])
    return {k: round(v, 6) for k, v in values.items()}


def host(samples):
    out = dict(samples=len(samples), power=Counter(s['power'] for s in samples))
    for field in ('actual_mhz', 'busy_pct', 'queue', 'disk_ms'):
        values = [s[field] for s in samples if s.get(field) is not None]
        out[field] = dict(median=round(median(values), 4), peak=max(values)) if values else None
    return out


def read_group(folder, name):
    trial = json.loads((folder / (name + '.json')).read_bytes())
    trace = json.loads((folder / ('host-' + name + '.json')).read_bytes())
    rows, samples = trial['rows'], trace['rows']
    if (trace['status'] != 0 or not samples or any(x['start'] >= x['end'] for x in samples)
            or any(x['end'] != y['start'] for x, y in zip(samples, samples[1:]))):
        raise ValueError(f'{name} incomplete host trace')
    if (not rows or len(rows) % 2 or rows[0]['origin'] < samples[0]['start']
            or rows[-1]['origin'] + rows[-1]['total'] > samples[-1]['end']
            or any(x['origin'] + x['total'] > y['origin'] for x, y in zip(rows, rows[1:]))):
        raise ValueError(f'{name} incomplete, overlapping or uncovered launches')
    pairs = []
    for i in range(0, len(rows), 2):
        pair = {r['build']: r for r in rows[i:i + 2]}
        if set(pair) != set(SIDES) or any(r['n'] != i // 2 for r in pair.values()):
            raise ValueError(f'{name} invalid pair at row {i}')
        item = dict(group=name, n=i // 2, first=rows[i]['build'], hostToFile={})
        for side, row in pair.items():
            item[side] = phases(row)
            start = row['origin']
            item['hostToFile'][side] = host([s for s in samples if
                                              s['start'] < start + row['placed'] and s['end'] > start])
        item['delta'] = {k: round(item['after'][k] - v, 6) for k, v in item['before'].items()}
        pairs.append(item)
    return pairs, host(samples)


def distribution(values):
    times = sorted(values)
    return {key: round(times[math.ceil(q * len(times)) - 1], 4)
            for key, q in [('p50', .5), ('p95', .95), ('p99', .99), ('max', 1)]}


def summarize(pairs):
    deltas = [p['delta'] for p in pairs]
    slower = [d for d in deltas if d['placed'] > 0]
    stages = {}
    for key in deltas[0]:
        diff = [d[key] for d in deltas]
        stages[key] = {side: distribution(p[side][key] for p in pairs) for side in SIDES}
        stages[key].update(faster=sum(t < 0 for t in diff), slower=sum(t > 0 for t in diff),
                           medianDelta=round(median(diff), 6))
    return dict(pairs=len(pairs), phases=stages,
                slowerWithLaterState=sum(d['state'] > 0 for d in slower),
                slowerLargestIncrease=Counter(max(PARTS, key=d.get) for d in slower))


def report(folder, groups=GROUPS):
    if not groups or len(groups) != len(set(groups)):
        raise ValueError('Require distinct launch groups')
    pooled, results = [], {}
    for name in groups:
        pairs, context = read_group(Path(folder), name)
        pooled.extend(pairs)
        results[name] = dict(host=context, **summarize(pairs))
    peaks = {key: max(pooled, key=lambda p: p[key]['placed']) for key in (*SIDES, 'delta')}
    by_order = {k: summarize(rows) for k in SIDES if (rows := [p for p in pooled if p['first'] == k])}
    return dict(all=summarize(pooled), firstBuild=by_order, groups=results, placementPeaks=peaks)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('groups', nargs='*', default=GROUPS)
    args = parser.parse_args()
    print(json.dumps(report(args.folder, args.groups), indent=2, allow_nan=False))
