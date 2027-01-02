"""Count clocks only in saved observer metadata. No market prices, trigger,
strategy or account evaluation. Does not read a tape or run the engine.

Use py -3.13 -B docs/evidence253/entry_clocks.py. The 09:25–14:45 interval
is local. The raw publication observations underlying these saved rows may
be more frequent. Neither six-minute window count is a count of actual
setups or evidence of returns. The script does not reconstruct candles.
"""
from collections import defaultdict
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
DAYS = ('2026-12-28', '2026-12-29', '2026-12-30', '2026-12-31', '2027-01-01')


def measure(day):
    rows = fresh = regressed = 0
    stamps = []
    with (ROOT / 'data' / 'evidence' / (day + '.jsonl')).open('rb') as file:
        for row in file:
            # Decode just the two clock fields. Fail on an unknown schema.
            t = float(row.split(b',', 1)[0].split(b':', 1)[1])
            if not 9*3600 + 25*60 <= (t + 19800) % 86400 < 14*3600 + 45*60:
                continue
            rows += 1
            c = json.loads(row.split(b'"quoteClock":', 1)[1].split(b'}', 1)[0]+b'}')
            p, r, a = c['print'], c['receivedAge'], c['printAge']
            if (c['guard'] is not False or c['feed'] != 'LIVE' or
                    not all(type(v) in (int, float) for v in (p, r, a)) or
                    not (0 <= t-p <= 3 and 0 <= r <= 3 and 0 <= a <= 3 and abs(t-p-a) <= .00051)):
                continue
            fresh += 1
            if stamps and p < stamps[-1]:
                regressed += 1
            if not stamps or p > stamps[-1]:
                stamps.append(p)

    minutes = defaultdict(list)
    for stamp in stamps:
        minutes[int(stamp//60)].append(stamp)
    occupied = dense = 0
    for m in minutes:
        # Existence of actual timestamps in five prior minutes and the
        # next minute. No account, basket, direction or publication analysis.
        if not all(i in minutes for i in range(m-5, m)):
            continue
        occupied += 1
        seq = [x for i in range(m-5, m+1) for x in minutes[i]]
        # Sensitivity diagnostic only. Requiring all six minutes to have
        # no two distinct fresh prints >4.5s apart conflates trading
        # frequency with continuity of the observer's message stream.
        edges = all(minutes[i][0]-60*i <= 4.5 and 60*(i+1)-minutes[i][-1] <= 4.5
                    for i in range(m-5, m))
        dense += int(edges and max(b-a for a, b in zip(seq, seq[1:])) <= 4.5)
    return dict(date=day, observed=rows, freshIncludingRepeats=fresh, regressedAmongFresh=regressed,
                distinctAdvancingStamps=len(stamps), minutesWithStamps=len(minutes),
                medianDistinctStampsPerObservedMinute=median(map(len, minutes.values())),
                printGapsOver4p5s=sum(b-a > 4.5 for a, b in zip(stamps, stamps[1:])),
                sixAdjacentMinutesWithStamps=occupied, denseSixMinuteWindows=dense)


if __name__ == '__main__':
    print(json.dumps([measure(day) for day in DAYS], indent=2))
