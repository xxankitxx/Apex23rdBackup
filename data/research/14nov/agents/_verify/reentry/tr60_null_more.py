"""extra uniform random-time null seeds for rx20_tr60 on found + judged (same trades per day, same sides, same exits,
entry seconds uniform over the idea's active seconds 2224..20494), to rank the idea against a wider null. Also checks
the cached champion trades' pricing mode against the idea's on the same sessions. Read-only on shared files."""
import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
_orig = arena._minute_feats
arena._minute_feats = lambda day: _orig(day) if os.path.exists(os.path.join(arena.FE, f"{day}.parquet")) else None
OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\reentry"
EXITS = dict(trail=60.0); LO, HI = 2224, 20494
SEEDS = list(range(1001, 1021))
B = pd.read_parquet(os.path.join(OUT, "tr60_base.parquet"))
C = arena.champion_trades()
V = pd.read_parquet(os.path.join(OUT, "tr60_trades_verify.parquet"))
for sp in ("found", "judged"):
    cd = C[C.day.isin(V[V.split == sp].day.unique())]
    vd = V[V.split == sp]
    print(sp, "champion cache price modes", cd.price.value_counts().to_dict(), "| idea price modes", vd.price.value_counts().to_dict())
    mm = cd.groupby("day").price.first().to_frame("c").join(vd.groupby("day").price.first().to_frame("v"), how="inner")
    print("  sessions where champion cache and idea are priced differently:", mm[mm.c != mm.v].index.tolist())
t0 = time.time()
rows = []
DAYS = {sp: [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
        for sp in ("found", "judged")}
for sp in ("found", "judged"):
    Bs = B[B.split == sp]
    res = {s: [] for s in SEEDS}; rngs = {s: np.random.default_rng(s) for s in SEEDS}
    for d, g in Bs.groupby("day"):
        ctx = arena.context(d)
        n = len(g); sides = g.side.tolist()
        for s in SEEDS:
            r = rngs[s]; best = []
            for _ in range(60):
                ii = np.sort(r.integers(LO, HI + 1, n)); sd = list(r.permutation(sides))
                tt = arena.run_day(ctx, [(int(i), sd[k], "null", EXITS) for k, i in enumerate(ii)])
                if len(tt) > len(best):
                    best = tt
                if len(tt) == n:
                    break
            res[s] += best
    for s in SEEDS:
        st = arena.stats(pd.DataFrame(res[s]), DAYS[sp])
        rows.append(dict(split=sp, seed=s, **st))
    print(sp, "done", round(time.time() - t0), flush=True)
R = pd.DataFrame(rows)
R.to_csv(os.path.join(OUT, "tr60_null_more_rows.csv"), index=False)
pd.set_option("display.width", 220)
print(R[["split", "seed", "trades", "winners", "per_trade", "day_sum", "t"]].to_string(index=False))
idea = {"found": (5.63, 429.1), "judged": (2.15, 199.6)}
old = pd.read_csv(os.path.join(OUT, "tr60_tests_rows.csv"))
for sp in ("found", "judged"):
    o = old[old.variant.str.startswith("null") & (old.split == sp)]
    x = pd.concat([R[R.split == sp][["per_trade", "day_sum"]], o[["per_trade", "day_sum"]]])
    pt, ds = idea[sp]
    print(sp, "nulls", len(x), "mean per_trade", round(x.per_trade.mean(), 2), "sd", round(x.per_trade.std(), 2),
          "| mean day_sum", round(x.day_sum.mean(), 1), "sd", round(x.day_sum.std(), 1),
          "| nulls >= idea per_trade", int((x.per_trade >= pt).sum()), " nulls >= idea day_sum", int((x.day_sum >= ds).sum()))
print("secs", round(time.time() - t0))
