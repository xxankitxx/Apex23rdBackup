"""finalist 3 (plateau neighbour), judged once; then a diagnostic: does the forward's 15-s noise differ by split
(recorded window vs broker 1-s history), which would change how often the CUSUM fires."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd, arena, kcp
R = arena.evaluate(os.path.join(HERE, "gen_cusum_flip_h55.py"), name="F3_cusum_flip_h55", splits=("judged", "window"),
                   save=os.path.join(HERE, "trades", "final__F3_cusum_flip_h55.parquet"))
arena.record("kalman_cp", "F3_cusum_flip_h55_FINAL", R, "final: judged + window, once (plateau neighbour)")
arena.report(R); R.to_csv(os.path.join(HERE, "R_final3.csv"), index=False)
rows = []
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp)[::3 if sp != "window" else 1]:
        if arena.is_expiry(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        em = kcp._em(ctx); g, f, z = kcp.zret(ctx["D"], em, 15)
        r = np.diff(f); r = r[np.isfinite(r)]
        ac = np.corrcoef(r[1:], r[:-1])[0, 1]
        rows.append(dict(split=sp, day=d, ac1=ac, sd15=r.std(), em=em, ratio=r.std() / (em * np.sqrt(15 / 22500.0)),
                         flips=len(kcp.sig_cusum(ctx, s=15, k=0.25, h=6.0, mode="flip"))))
X = pd.DataFrame(rows); X.to_csv(os.path.join(HERE, "noise_by_split.csv"), index=False)
print(X.groupby("split")[["ac1", "sd15", "em", "ratio", "flips"]].mean().round(3))
print("done final3")
