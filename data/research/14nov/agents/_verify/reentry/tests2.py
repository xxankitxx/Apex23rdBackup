"""extra skeptic tests for rx20 (found + judged): base re-run in the same pass, a time-of-day-matched null
(entry seconds drawn from the idea's own pooled entry-time distribution +-300 s, same trades per day, same sides,
5 seeds), and a side flip (same seconds, opposite side)."""
import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
_orig = arena._minute_feats
arena._minute_feats = lambda day: _orig(day) if os.path.exists(os.path.join(arena.FE, f"{day}.parquet")) else None
OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\reentry"
g = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\reentry\gen_rx20.py")
POOLT = (pd.read_parquet(os.path.join(OUT, "trades_rx20_verify.parquet")).i_in - 1).to_numpy()
SEEDS = [101, 202, 303, 404, 505]
OPP = {"CE": "PE", "PE": "CE"}
T = {k: [] for k in ["base", "flip"] + [f"tod{s}" for s in SEEDS]}
rngs = {s: np.random.default_rng(s) for s in SEEDS}
t0 = time.time()
for sp in ("found", "judged"):
    for d in arena.sessions(sp):
        if arena.is_expiry(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = g(ctx) or []
        base = arena.run_day(ctx, sig)
        for t in base: t["split"] = sp
        T["base"] += base
        fl = arena.run_day(ctx, [(s[0], OPP[s[1]], "flip") for s in sig])
        for t in fl: t["split"] = sp
        T["flip"] += fl
        n = len(base); sides = [t["side"] for t in base]
        for s in SEEDS:
            if n == 0:
                continue
            r = rngs[s]; best = []
            for _ in range(60):
                ii = np.sort(np.clip(r.choice(POOLT, n) + r.integers(-300, 301, n), 60, 345 * 60))
                sd = list(r.permutation(sides))
                tt = arena.run_day(ctx, [(int(i), sd[k], "tod") for k, i in enumerate(ii)])
                if len(tt) > len(best):
                    best = tt
                if len(tt) == n:
                    break
            for t in best: t["split"] = sp
            T[f"tod{s}"] += best
    print(sp, "done", round(time.time() - t0), flush=True)
rows = []
for k, v in T.items():
    df = pd.DataFrame(v)
    df.to_parquet(os.path.join(OUT, f"tests2_{k}.parquet"))
    for sp in ("found", "judged"):
        days = arena.sessions(sp)
        dd = [d for d in days if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
        rows.append(dict(variant=k, split=sp, **arena.stats(df[df.split == sp], dd)))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(OUT, "tests2_rows.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(R.to_string(index=False))
print("secs", round(time.time() - t0))
