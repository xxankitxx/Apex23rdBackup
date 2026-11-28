import numpy as np, pandas as pd
A = pd.read_parquet("found_minutes.parquet")
g = A.groupby("day")
A["sk5"] = A.o_skew - g.o_skew.shift(5); A["sk15"] = A.o_skew - g.o_skew.shift(15)
A["sk_rich"] = A.o_skew - g.o_skew.transform(lambda s: s.expanding(10).median())
# IV move unexplained by price: regress o_iv15 on f_mom15 per day type (global coefficient, found split)
A["exp"] = A.c_dte == 0
for nm, B in A.groupby("exp"):
    print("==== expiry" if nm else "==== normal", len(B), B.day.nunique())
    feats = ["o_iv5", "o_iv15", "o_iv_rich", "o_skew", "sk5", "sk15", "sk_rich", "f_mom5", "f_mom15", "f_mom30", "o_pcr", "o_vol_pace"]
    tg = ["fw5", "fw15", "fw30", "fw60", "iv_fw15", "iv_fw30", "iv_fw60"]
    C = B[feats + tg].rank().corr().loc[feats, tg]
    print(C.round(3).to_string())
