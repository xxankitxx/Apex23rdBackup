"""skeptic tests for rx20: delay 30/120 s and a random-time null (same trades per day, same sides), one pass per day.
Read-only on shared files (minute-feature builder disabled; rx20 does not read ctx['M'])."""
import sys, os, time, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
_orig = arena._minute_feats
arena._minute_feats = lambda day: _orig(day) if os.path.exists(os.path.join(arena.FE, f"{day}.parquet")) else None
OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\reentry"
g = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\reentry\gen_rx20.py")
LO, HI = 2224, 20494                      # the idea's own signal seconds, min..max over all splits (minute 37..341)
SEEDS = [11, 23, 37, 41, 53]
DELAYS = [30, 120]
T = {k: [] for k in ["base"] + [f"d{x}" for x in DELAYS] + [f"null{s}" for s in SEEDS]}
rngs = {s: np.random.default_rng(s) for s in SEEDS}
miss = {s: 0 for s in SEEDS}
t0 = time.time()
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp):
        if arena.is_expiry(d):
            continue                     # the idea returns [] on expiry days
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = g(ctx) or []
        base = arena.run_day(ctx, sig)
        for t in base: t["split"] = sp
        T["base"] += base
        for x in DELAYS:
            tt = arena.run_day(ctx, [(s[0] + x, s[1], s[2]) for s in sig])
            for t in tt: t["split"] = sp
            T[f"d{x}"] += tt
        n = len(base); sides = [t["side"] for t in base]
        for s in SEEDS:
            r = rngs[s]
            if n == 0:
                continue
            best = []
            for _ in range(60):
                ii = np.sort(r.integers(LO, HI + 1, n))
                sd = list(r.permutation(sides))
                tt = arena.run_day(ctx, [(int(i), sd[k], "null") for k, i in enumerate(ii)])
                if len(tt) > len(best):
                    best = tt
                if len(tt) == n:
                    break
            miss[s] += n - len(best)
            for t in best: t["split"] = sp
            T[f"null{s}"] += best
    print(sp, "done", round(time.time() - t0), flush=True)
rows = []
for k, v in T.items():
    df = pd.DataFrame(v)
    df.to_parquet(os.path.join(OUT, f"tests_{k}.parquet"))
    for sp in ("found", "judged", "window"):
        days = arena.sessions(sp)
        dd = [d for d in days if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
        st = arena.stats(df[df.split == sp] if len(df) else df, dd)
        rows.append(dict(variant=k, split=sp, **st))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(OUT, "tests_rows.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(R.to_string(index=False))
print("null shortfall (trades the null could not place):", miss)
print("secs", round(time.time() - t0))
