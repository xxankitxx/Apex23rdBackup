"""Skeptic checks of orb_late: delay (+30 s, +120 s) and a random-entry null (5 fixed seeds) matched to the idea's own
trades per day (count, side, tag window), priced through arena.run_day exactly as the idea. One pass over the days."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\opening"
GEN = r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py"
gen = arena.load_gen(GEN)
SEEDS = [11, 23, 37, 41, 53]
WIN = {"orb30": (60 * 60, 225 * 60), "orb60": (60 * 60, 255 * 60)}
I = pd.read_parquet(os.path.join(V, "tr_repro.parquet"))          # the idea's own trades (v1_repro.py)
C = arena.champion_trades()


def ddays(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


out = {}          # variant -> list of trades
def add(v, ts, sp):
    for t in ts:
        t["split"] = sp
    out.setdefault(v, []).extend(ts)


def place(ctx, plan, rng, tagname):
    """sequentially place len(plan) random entries (side, tag) inside the tag's window, after the previous exit."""
    got = []; free = arena.NORM["t0"]
    for side, tag in plan:
        lo, hi = WIN[tag]
        for _ in range(30):
            a = max(lo, free)
            if a >= hi:
                break
            r = int(rng.integers(a, hi))
            ts = arena.run_day(ctx, [(r, side, tagname)])
            if ts:
                got += ts; free = ts[-1]["i_out"] + 60
                break
    return got


t0 = time.time()
for sp in ("found", "judged", "window"):
    days = ddays(sp)
    Isp = I[I.split == sp].sort_values(["day", "i_in"])
    # variant B: the split's sides permuted across its trades (same overall side mix, sides no longer day-matched)
    permB = {s: np.random.default_rng(1000 + s).permutation(Isp.side.to_numpy()) for s in SEEDS}
    Isp = Isp.reset_index(drop=True)
    for d in days:
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        add("idea", arena.run_day(ctx, sig), sp)
        for dl in (30, 120):
            add(f"delay{dl}", arena.run_day(ctx, [(int(s[0]) + dl, s[1], s[2]) for s in sig]), sp)
        rows = Isp[Isp.day == d]
        if not len(rows):
            continue
        for s in SEEDS:
            rng = np.random.default_rng(s * 100003 + int(d.replace("-", "")))
            add(f"nullA_{s}", place(ctx, list(zip(rows.side, rows.tag)), rng, "nullA"), sp)
            rngb = np.random.default_rng(s * 7919 + int(d.replace("-", "")))
            add(f"nullB_{s}", place(ctx, list(zip(permB[s][rows.index.to_numpy()], rows.tag)), rngb, "nullB"), sp)
    print(sp, "done", f"{time.time() - t0:.0f}s", flush=True)

res = []
for v, ts in out.items():
    T = pd.DataFrame(ts)
    T.to_parquet(os.path.join(V, f"tr_{v}.parquet"))
    for sp in ("found", "judged", "window"):
        days = ddays(sp)
        Tt = T[T.split == sp] if len(T) else T
        st = arena.stats(Tt, days)
        Ct = C[C.day.isin(days)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        st["pooled_gain"] = round(arena.stats(both, days).get("day_sum", 0) - arena.stats(Ct, days).get("day_sum", 0), 1)
        if len(Tt):
            st["pe_share"] = round(100 * (Tt.side == "PE").mean(), 1)
        res.append(dict(variant=v, split=sp, **st))
R = pd.DataFrame(res)
R.to_csv(os.path.join(V, "res_delay_null.csv"), index=False)
pd.set_option("display.width", 250)
print(R[["variant", "split", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain", "pe_share"]].to_string(index=False))
print(f"{time.time() - t0:.0f}s")
