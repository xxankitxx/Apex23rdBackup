"""Measure which kind of entry pays in each part of the session, normal vs expiry days, on the FOUND split only.
Each trigger x direction x time bucket is run separately through arena.run_day (one position at a time, the
champion's exit ladder for the day type), so a bucket's trades are not crowded out by an earlier bucket's.
Pricing is arena's own (real-IV where the minute history exists); it is only memoised per day here."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import arena
import families as F

_orig = arena._price
_memo = {}


def _price(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _memo:
        _memo[k] = _orig(D, K, side, mode)
    return _memo[k]


arena._price = _price
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "measure_found.parquet")

if __name__ == "__main__":
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6
    days = arena.sessions("found")[:lim]
    rows = []; t0 = time.time(); nd = 0
    for d in days:
        exp = arena.is_expiry(d)
        if exp and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        _memo.clear()
        trig = F.triggers(ctx)
        nd += 1
        for name, ev in trig.items():
            for mode in ("follow", "fade"):
                sig = [(i, F.side_of(s, mode), name) for i, s in ev]
                for a, b, bn in F.BUCKETS:
                    sb = [x for x in sig if a <= x[0] < b]
                    if not sb:
                        continue
                    for t in arena.run_day(ctx, sb):
                        t.update(trig=name, mode=mode, bucket=bn, typ="expiry" if exp else "normal")
                        rows.append(t)
        if nd % 10 == 0:
            print(d, nd, len(rows), round(time.time() - t0), flush=True)
    T = pd.DataFrame(rows)
    T.to_parquet(OUT)
    print("days", nd, "trades", len(T), "secs", round(time.time() - t0))
