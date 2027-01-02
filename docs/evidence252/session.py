"""Count already saved observations and join them to booked paper trades.
Run with Python 3.13. Reads two local files. No market, feed or strategy imports.
"""
import csv
import json
from math import ceil
from datetime import datetime, timedelta, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / 'data'
DAY = '2027-01-01'
IST = timezone(timedelta(hours=5, minutes=30))


def count():
    with (DATA / 'paper' / f'trades_{DAY}.csv').open(encoding='utf-8-sig', newline='') as file:
        trades = list(csv.DictReader(file))
    groups = {}
    ages, missing, n = [], 0, 0
    with (DATA / 'evidence' / f'{DAY}.jsonl').open('rb') as file:
        for line in file:
            r = json.loads(line)
            if not r.get('trade'):
                continue
            key, start, *_ = r['trade']
            x = r.get('heldExit') or {}
            rows = groups.setdefault((key, start), [])
            good = x.get('netRs') is not None
            rows.append((r['at'], x.get('netRs')))
            n += 1
            if good:
                ages.append(r['at'] - min(x['quoteAt'], x['depthAt']))
            elif any(p[0] == x.get('contract') and 'Depth missing, stale or changed' in p
                     for p in r.get('prices') or []):
                missing += 1
    assert len(groups) == len(trades)
    results = []
    for (key, start), rows in sorted(groups.items(), key=lambda i: i[0][1]):
        time = datetime.fromtimestamp(start, IST).strftime('%H:%M:%S')
        t, = [t for t in trades if t['time_in'] == time and
              key == f"NIFTY|OPT|{t['expiry']}|{int(float(t['strike']))}|{t['rr']}"]
        valid = sorted((at, v) for at, v in rows if v is not None)
        clocks = [start] + [at for at, v in valid] + [start + float(t['hold_s'])]
        results.append(dict(start=time, contract=key, units=int(t['qty']),
                            samples=len(rows), full=len(valid),
                            longestGapS=round(max(b-a for a,b in zip(clocks,clocks[1:])),3),
                            highestSavedNet=round(max(v for at, v in valid), 2),
                            entry=t['fill_in'], exit=t['fill_out'], bookedNet=float(t['net_rs'])))
    ages.sort()
    return dict(samples=n, full=len(ages), missingDepthReason=missing,
                olderInputAgeSeconds=[round(ages[ceil(len(ages)*p)-1],3) for p in (.5,.95,1)],
                trades=results)


if __name__ == '__main__':
    print(json.dumps(count(), indent=2))
