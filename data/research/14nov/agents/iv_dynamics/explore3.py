import numpy as np, pandas as pd
A = pd.read_parquet("found_minutes.parquet")
g = A.groupby("day")
A["sk5"] = A.o_skew - g.o_skew.shift(5); A["sk15"] = A.o_skew - g.o_skew.shift(15)
A["sk_rich"] = A.o_skew - g.o_skew.transform(lambda s: s.expanding(10).median())
A["exp"] = A.c_dte == 0
pd.set_option("display.width", 200)
for nm, B in A.groupby("exp"):
    B = B.copy()
    print("==== expiry" if nm else "==== normal")
    print(B[["sk5", "f_mom5", "o_iv5", "f_mom1", "hw_mv5", "sis_lead5"]].corr().round(2).to_string())
    # partial: residual of sk5 on f_mom5
    ok = B[["sk5", "f_mom5", "fw5", "fw15"]].dropna()
    b = np.polyfit(ok.f_mom5, ok.sk5, 1)
    B.loc[ok.index, "sk5r"] = ok.sk5 - np.polyval(b, ok.f_mom5)
    for f in ("sk5", "sk5r", "sk_rich", "o_iv_rich", "o_iv5"):
        q = pd.qcut(B[f], 10, labels=False, duplicates="drop")
        t = B.groupby(q)[["fw5", "fw15", "fw30", "iv_fw15", "iv_fw30"]].mean().round(2)
        t["n"] = B.groupby(q).size(); t["x"] = B.groupby(q)[f].mean().round(2)
        print("--", f); print(t.to_string())
