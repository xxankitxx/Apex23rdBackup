"""B1: per-minute entry outcomes through the arena's own pricing and exit ladder (found split only).
For every session, every decision second i = 60*m + 59 inside the day type's entry window, and both sides, the trade
the arena would make if the idea signalled there (strike pick, real-IV / model price, the default ladder; plus one
alternative ladder L2 = hold 1800 s on normal days). Lets the regime rules (which all fire at minute ends) be
simulated exactly (one position at a time, cool 60 s) without re-pricing. Replicates arena.run_day's internals with a
per-day price cache; checked against arena.trades in b2_check.py."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
import arena
from apex import fastlab as FL

OUT = r"D:\ApexOptions\data\research\14nov\agents\regime\cache_found.parquet"
ALT = {"normal": dict(hold=1800), "expiry": dict(hold=600)}


def day_rows(day):
    ctx = arena.context(day)
    if ctx is None:
        return []
    D = ctx["D"]
    typ = "expiry" if D["dte0"] else "normal"
    if typ == "expiry" and not arena.has_wx(day):
        return []
    mode = "realiv" if arena.has_wx(day) else ("model" if not D["dte0"] else None)
    if mode is None:
        return []
    base = arena.EXP if D["dte0"] else arena.NORM
    P1 = dict(base); P2 = dict(base, **ALT[typ])
    cache = {}
    out = []
    for m in range(0, 375):
        i = 60 * m + 59
        if i < base["t0"] or i > base["t1"]:
            continue
        for side in ("CE", "PE"):
            K = arena.pick_strike(D, i, side, base["dt"])
            if K is None:
                continue
            key = (K, side)
            if key not in cache:
                px, how = arena._price(D, K, side, mode)
                if px is None:
                    cache[key] = None
                else:
                    o = np.full((arena.N, 1, 2, 2), np.nan, np.float32)
                    c = 0 if side == "CE" else 1
                    o[:, 0, c, 0] = px * (1 - arena.HALF); o[:, 0, c, 1] = px * (1 + arena.HALF)
                    Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                    cache[key] = (Dm, how)
            if cache[key] is None:
                continue
            Dm, how = cache[key]
            r = dict(day=day, typ=typ, i=i, m=m, side=side, K=K, price=how)
            for nm, P in (("a", P1), ("b", P2)):
                t = FL.exit_ladder(Dm, i, side, 0, P, None)
                if t is None:
                    r.update({f"ret_{nm}": np.nan, f"out_{nm}": -1, f"why_{nm}": "", f"pk_{nm}": np.nan})
                else:
                    r.update({f"ret_{nm}": t["ret"], f"out_{nm}": t["i_out"], f"why_{nm}": t["why"], f"pk_{nm}": t["peak"]})
            out.append(r)
    return out


def main():
    days = arena.sessions("found")
    rows = []; t0 = time.time()
    for k, d in enumerate(days):
        rows += day_rows(d)
        if k % 10 == 0:
            print(k, d, len(rows), round(time.time() - t0), flush=True)
    pd.DataFrame(rows).to_parquet(OUT)
    print("done", len(rows), round(time.time() - t0))


if __name__ == "__main__":
    main()
