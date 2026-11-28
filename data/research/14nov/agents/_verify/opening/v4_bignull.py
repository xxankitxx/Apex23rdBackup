"""Larger null for orb_late on found + judged (normal days), priced through arena.run_day:
  A: same day, same count, same side, same tag window, random second (40 seeds)
  B: same day and count, sides permuted across the split's trades, random second (40 seeds)
  C: same entry second and side, a random OTHER normal day of the same split (20 seeds) - time-of-day matched.
Prices are memoised per day (arena._price wrapped; results identical)."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\opening"
WIN = {"orb30": (60 * 60, 225 * 60), "orb60": (60 * 60, 255 * 60)}
I = pd.read_parquet(os.path.join(V, "tr_repro.parquet"))
SA = list(range(201, 241)); SC = list(range(301, 321))
_orig = arena._price; MEMO = {}
def _p(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in MEMO:
        MEMO[k] = _orig(D, K, side, mode)
    return MEMO[k]
arena._price = _p


def ddays(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def place(ctx, plan, rng):
    got = []; free = arena.NORM["t0"]
    for side, tag in plan:
        lo, hi = WIN[tag]
        for _ in range(30):
            a = max(lo, free)
            if a >= hi:
                break
            ts = arena.run_day(ctx, [(int(rng.integers(a, hi)), side, "null")])
            if ts:
                got += ts; free = ts[-1]["i_out"] + 60
                break
    return got


rows = []; t0 = time.time()
for sp in ("found", "judged"):
    days = ddays(sp)
    Isp = I[I.split == sp].sort_values(["day", "i_in"]).reset_index(drop=True)
    permB = {s: np.random.default_rng(5000 + s).permutation(Isp.side.to_numpy()) for s in SA}
    # C assignments: each idea trade -> a random other day of the split, same second (i_in - 1 = the signal) and side
    asg = {}
    for s in SC:
        rng = np.random.default_rng(9000 + s)
        for r in Isp.itertuples():
            d2 = r.day
            while d2 == r.day:
                d2 = days[int(rng.integers(len(days)))]
            asg.setdefault(d2, {}).setdefault(s, []).append((int(r.i_in) - 1, r.side, "nullC"))
    acc = {}
    for d in days:
        MEMO.clear()
        rr = Isp[Isp.day == d]
        if not len(rr) and d not in asg:
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        if len(rr):
            for s in SA:
                acc.setdefault(("A", s), []).extend(place(ctx, list(zip(rr.side, rr.tag)), np.random.default_rng(s * 100003 + int(d.replace("-", "")))))
                acc.setdefault(("B", s), []).extend(place(ctx, list(zip(permB[s][rr.index.to_numpy()], rr.tag)), np.random.default_rng(s * 7919 + int(d.replace("-", "")))))
        for s, sig in asg.get(d, {}).items():
            acc.setdefault(("C", s), []).extend(arena.run_day(ctx, sig))
    for (v, s), ts in acc.items():
        st = arena.stats(pd.DataFrame(ts), days)
        rows.append(dict(split=sp, null=v, seed=s, **st))
    print(sp, "done", f"{time.time() - t0:.0f}s", flush=True)
R = pd.DataFrame(rows)
R.to_csv(os.path.join(V, "res_bignull.csv"), index=False)
idea = {"found": (1.78, 149.4), "judged": (5.37, 467.5)}
for (sp, v), g in R.groupby(["split", "null"]):
    pt, ds = idea[sp]
    print(f"{sp:6s} null{v}: n={len(g)} trades~{g.trades.mean():.1f}  per_trade mean {g.per_trade.mean():.2f} sd {g.per_trade.std():.2f} max {g.per_trade.max():.2f}"
          f"  | day_sum mean {g.day_sum.mean():.1f} sd {g.day_sum.std():.1f} max {g.day_sum.max():.1f}"
          f"  | idea beats per_trade in {int((g.per_trade < pt).sum())}/{len(g)}, day_sum in {int((g.day_sum < ds).sum())}/{len(g)}"
          f"  z_pt {(pt - g.per_trade.mean()) / g.per_trade.std():.2f} z_ds {(ds - g.day_sum.mean()) / g.day_sum.std():.2f}")
print(f"{time.time() - t0:.0f}s")
