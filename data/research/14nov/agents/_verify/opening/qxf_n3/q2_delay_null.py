"""Skeptic checks of qxf_n3, one pass over normal days of found / judged / window, priced through arena.run_day exactly
as the idea (harness pricing; prices memoised per day, results identical):
  idea            the generator as is
  delay30/60/120  every signal shifted 30 / 60 / 120 s later
  idea_model, delay30_model   the same on the constant-IV model (the pricing most of the claim's found run used)
  nullA_s         same day, same count, same side as the idea's executed trades, random second in the idea's active
                  hours (decision seconds 60k+59, k = 60..329 -> [3659, 19800)), placed after the previous exit + 60 s
                  seeds: the fixed 5 [11,23,37,41,53] + 40 more (101..140) for a distribution
  nullB_s         as A but the sides permuted across the split's trades (same overall side mix), 20 seeds
  nullC_s         the idea's exact signal second and side, on a random OTHER normal day of the split, 20 seeds
                  (time-of-day matched; tests whether the day's own break matters)"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\opening\qxf_n3"
gen = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\opening\gen_qxf_n3.py")
LO, HI = 60 * 60 + 59, 330 * 60
SA = [11, 23, 37, 41, 53] + list(range(101, 141))
SB = list(range(201, 221)); SC = list(range(301, 321))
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


def place(ctx, sides, rng):
    got = []; free = arena.NORM["t0"]
    for side in sides:
        for _ in range(30):
            a = max(LO, free)
            if a >= HI:
                break
            ts = arena.run_day(ctx, [(int(rng.integers(a, HI)), side, "null")])
            if ts:
                got += ts; free = ts[-1]["i_out"] + 60
                break
    return got


acc = {}
def add(v, ts, sp):
    for t in ts:
        t["split"] = sp
    acc.setdefault(v, []).extend(ts)


t0 = time.time()
plan = {}
for sp in ("found", "judged", "window"):
    days = ddays(sp)
    # pass 1: the idea and its delays (need the idea's trades first for the nulls)
    ideaT = {}
    for d in days:
        MEMO.clear()
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        tr = arena.run_day(ctx, sig); ideaT[d] = tr; add("idea", tr, sp)
        for dl in (30, 60, 120):
            add(f"delay{dl}", arena.run_day(ctx, [(int(s[0]) + dl, s[1], s[2]) for s in sig]), sp)
        add("idea_model", arena.run_day(ctx, sig, "model"), sp)
        add("delay30_model", arena.run_day(ctx, [(int(s[0]) + 30, s[1], s[2]) for s in sig], "model"), sp)
    I = pd.DataFrame([t for d in days for t in ideaT.get(d, [])]).sort_values(["day", "i_in"]).reset_index(drop=True)
    permB = {s: np.random.default_rng(5000 + s).permutation(I.side.to_numpy()) for s in SB}
    asg = {}
    for s in SC:
        rng = np.random.default_rng(9000 + s)
        for r in I.itertuples():
            d2 = r.day
            while d2 == r.day:
                d2 = days[int(rng.integers(len(days)))]
            asg.setdefault(d2, {}).setdefault(s, []).append((int(r.i_in) - 1, r.side, "nullC"))
    print(sp, "idea pass", f"{time.time() - t0:.0f}s", flush=True)
    # pass 2: the nulls
    for d in days:
        rr = I[I.day == d]
        if not len(rr) and d not in asg:
            continue
        MEMO.clear()
        ctx = arena.context(d)
        if ctx is None:
            continue
        if len(rr):
            for s in SA:
                add(f"nullA_{s}", place(ctx, list(rr.side), np.random.default_rng(s * 100003 + int(d.replace("-", "")))), sp)
            for s in SB:
                add(f"nullB_{s}", place(ctx, list(permB[s][rr.index.to_numpy()]), np.random.default_rng(s * 7919 + int(d.replace("-", "")))), sp)
        for s, sig in asg.get(d, {}).items():
            add(f"nullC_{s}", arena.run_day(ctx, sig), sp)
    print(sp, "null pass", f"{time.time() - t0:.0f}s", flush=True)

rows = []
for v, ts in acc.items():
    T = pd.DataFrame(ts)
    if v in ("idea", "delay30", "delay60", "delay120", "idea_model", "delay30_model"):
        T.to_parquet(os.path.join(V, f"tr_{v}.parquet"))
    for sp in ("found", "judged", "window"):
        Tt = T[T.split == sp] if len(T) else T
        st = arena.stats(Tt, ddays(sp))
        rs = (100 * (Tt.price == "realiv").mean()) if len(Tt) else np.nan
        rows.append(dict(variant=v, split=sp, realiv_share=round(rs, 1), **st))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(V, "res_delay_null.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
main = R[R.variant.isin(["idea", "delay30", "delay60", "delay120", "idea_model", "delay30_model"])]
print(main[["variant", "split", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "best_day", "realiv_share"]].to_string(index=False))
R["fam"] = R.variant.str.split("_").str[0]; R["seed"] = R.variant.str.split("_").str[-1]
idea = R[R.variant == "idea"].set_index("split")
for sp in ("found", "judged", "window"):
    pt, ds = idea.loc[sp, "per_trade"], idea.loc[sp, "day_sum"]
    for fam, seeds in (("nullA5", [str(s) for s in SA[:5]]), ("nullA", [str(s) for s in SA]), ("nullB", [str(s) for s in SB]), ("nullC", [str(s) for s in SC])):
        g = R[(R.fam == fam[:5]) & (R.split == sp) & (R.seed.isin(seeds))]
        print(f"{sp:6s} {fam:6s} n={len(g)} trades~{g.trades.mean():.1f} per_trade mean {g.per_trade.mean():.2f} sd {g.per_trade.std():.2f} max {g.per_trade.max():.2f}"
              f" | day_sum mean {g.day_sum.mean():.1f} sd {g.day_sum.std():.1f} max {g.day_sum.max():.1f}"
              f" | idea pt {pt:.2f} ds {ds:.1f} beats pt {int((g.per_trade < pt).sum())}/{len(g)} ds {int((g.day_sum < ds).sum())}/{len(g)}"
              f" z_pt {(pt - g.per_trade.mean()) / g.per_trade.std():.2f} z_ds {(ds - g.day_sum.mean()) / g.day_sum.std():.2f}", flush=True)
    g5 = R[(R.fam == "nullA") & (R.split == sp) & (R.seed.isin([str(s) for s in SA[:5]]))]
    print("   5 fixed seeds:", g5[["seed", "trades", "per_trade", "day_sum"]].to_dict("records"))
print(f"{time.time() - t0:.0f}s")
