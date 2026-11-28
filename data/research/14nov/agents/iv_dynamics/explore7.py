import numpy as np, pandas as pd
A = pd.read_parquet("found_minutes.parquet")
E = A[A.c_dte == 0].copy()
g = E.groupby("day")
E["sk15"] = E.o_skew - g.o_skew.shift(15); E["sk5"] = E.o_skew - g.o_skew.shift(5)
ok = E[["o_iv15", "f_mom15"]].dropna(); b = np.polyfit(ok.f_mom15, ok.o_iv15, 1); print("expiry beta15", b)
E["ivx15"] = E.o_iv15 - np.polyval([-0.00426, -0.025], E.f_mom15)
E["ivr15"] = E.o_iv15 / E.o_iv.shift(15)  # relative
E["z30"] = E.f_mom30 / E.c_em; E["z15"] = E.f_mom15 / E.c_em
for zc, thr in (("z15", 0.2), ("z15", 0.3), ("z30", 0.3), ("z30", 0.45)):
    for sgn in (1, -1):
        B = E[(sgn * E[zc] >= thr) & (E.minute <= 320)]
        for f in ("ivx15", "o_iv5", "sk15", "o_iv_rich", "o_vol_pace"):
            q = pd.qcut(B[f], 3, labels=False, duplicates="drop")
            t = B.groupby(q).agg(x=(f, "mean"), fw15=("fw15", "mean"), fw30=("fw30", "mean"), d=("day", "nunique"))
            t["fw15"] *= sgn; t["fw30"] *= sgn
            print(zc, thr, "up" if sgn > 0 else "dn", f.ljust(10), " | ".join(f"x={r.x:+.2f} cont15={r.fw15:+.1f} cont30={r.fw30:+.1f} d={r.d}" for _, r in t.iterrows()))
