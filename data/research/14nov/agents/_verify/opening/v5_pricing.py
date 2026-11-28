"""Pricing sensitivity: the found split (all real-IV priced) re-priced on the constant-IV model, the way most judged
sessions are priced today; idea and 10 null-A seeds under BOTH pricings on the same days."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\opening"
gen = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py")
WIN = {"orb30": (60 * 60, 225 * 60), "orb60": (60 * 60, 255 * 60)}
SEEDS = list(range(401, 411))
def ddays(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
def place(ctx, plan, rng, mode):
    got = []; free = arena.NORM["t0"]
    for side, tag in plan:
        lo, hi = WIN[tag]
        for _ in range(30):
            a = max(lo, free)
            if a >= hi:
                break
            ts = arena.run_day(ctx, [(int(rng.integers(a, hi)), side, "null")], mode)
            if ts:
                got += ts; free = ts[-1]["i_out"] + 60
                break
    return got
t0 = time.time(); days = ddays("found"); acc = {}
for d in days:
    ctx = arena.context(d)
    if ctx is None:
        continue
    sig = gen(ctx) or []
    for mode in ("model", None):
        tr = arena.run_day(ctx, sig, mode)
        acc.setdefault(("idea", mode or "harness"), []).extend(tr)
        plan = [(t["side"], t["tag"]) for t in arena.run_day(ctx, sig, None)]
        for s in SEEDS:
            acc.setdefault((f"nullA_{s}", mode or "harness"), []).extend(place(ctx, plan, np.random.default_rng(s * 31 + int(d.replace("-", ""))), mode))
rows = []
for (v, m), ts in acc.items():
    T = pd.DataFrame(ts)
    rows.append(dict(variant=v, pricing=m, **arena.stats(T, days), realiv_share=round(100 * (T.price == "realiv").mean(), 1) if len(T) else None))
R = pd.DataFrame(rows); R.to_csv(os.path.join(V, "res_pricing_found.csv"), index=False)
pd.set_option("display.width", 250)
print(R[R.variant == "idea"][["variant", "pricing", "trades", "winners", "per_trade", "day_sum", "t", "realiv_share"]].to_string(index=False))
N = R[R.variant != "idea"]
print(N.groupby("pricing")[["per_trade", "day_sum"]].agg(["mean", "std", "max"]).round(2).to_string())
print(f"{time.time() - t0:.0f}s")
