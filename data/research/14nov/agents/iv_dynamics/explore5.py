import numpy as np, pandas as pd
A = pd.read_parquet("found_normal_y.parquet")
A["z15"] = A.f_mom15 / A.c_em; A["z30"] = A.f_mom30 / A.c_em; A["z5"] = A.f_mom5 / A.c_em
pd.set_option("display.width", 200)
for zc, thr in (("z15", 0.35), ("z30", 0.45), ("z5", 0.2)):
    for sgn, side, fade in ((1, "up", "y_PE"), (-1, "dn", "y_CE")):
        B = A[sgn * A[zc] >= thr]
        cont = "y_CE" if fade == "y_PE" else "y_PE"
        print(f"== {zc} {side} >= {thr}: n={len(B)} days={B.day.nunique()} fade {B[fade].mean():.2f} cont {B[cont].mean():.2f}")
        for f in ("ivx15", "ivx5", "o_iv15", "sk15", "sk5", "o_iv_rich", "o_vol_pace"):
            q = pd.qcut(B[f], 3, labels=False, duplicates="drop")
            t = B.groupby(q)[[fade, cont]].mean().round(2); t["x"] = B.groupby(q)[f].mean().round(2); t["days"] = B.groupby(q).day.nunique()
            print("   ", f, " | ".join(f"x={r.x:+.2f} fade={r[fade]:+.2f} cont={r[cont]:+.2f} d={r.days}" for _, r in t.iterrows()))
