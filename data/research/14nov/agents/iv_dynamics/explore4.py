import os, glob, numpy as np, pandas as pd
FE = r"D:\ApexOptions\data\research\hist_wx\feat"
L = []
for p in sorted(glob.glob(os.path.join(FE, "2*.parquet"))):
    d = os.path.basename(p)[:10]
    if "2026-05-07" <= d <= "2026-10-16":
        L.append(pd.read_parquet(p, columns=["day", "minute", "y_CE", "y_PE"]))
Y = pd.concat(L, ignore_index=True)
A = pd.read_parquet("found_minutes.parquet").merge(Y, on=["day", "minute"])
A = A[A.c_dte > 0].copy()
g = A.groupby("day")
A["sk5"] = A.o_skew - g.o_skew.shift(5); A["sk15"] = A.o_skew - g.o_skew.shift(15)
A["sk_rich"] = A.o_skew - g.o_skew.transform(lambda s: s.expanding(10).median())
ok = A[["o_iv5", "f_mom5"]].dropna(); b = np.polyfit(ok.f_mom5, ok.o_iv5, 1); print("iv5 on mom5 beta", b)
A["ivx5"] = A.o_iv5 - np.polyval(b, A.f_mom5)
ok = A[["o_iv15", "f_mom15"]].dropna(); b = np.polyfit(ok.f_mom15, ok.o_iv15, 1); print("iv15 on mom15 beta", b)
A["ivx15"] = A.o_iv15 - np.polyval(b, A.f_mom15)
A["absfw30"] = A.fw30.abs()
A.to_parquet("found_normal_y.parquet")
print("base y_CE %.2f y_PE %.2f" % (A.y_CE.mean(), A.y_PE.mean()))
pd.set_option("display.width", 200)
for f in ("o_iv5", "o_iv15", "ivx5", "ivx15", "o_iv_rich", "o_skew", "sk5", "sk15", "sk_rich", "o_vol_pace"):
    q = pd.qcut(A[f], 10, labels=False, duplicates="drop")
    t = A.groupby(q)[["y_CE", "y_PE", "absfw30", "iv_fw30"]].mean().round(2)
    t["x"] = A.groupby(q)[f].mean().round(2)
    print("--", f); print(t.T.to_string())
