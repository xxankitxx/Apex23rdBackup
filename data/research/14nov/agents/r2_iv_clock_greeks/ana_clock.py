"""IV clock and real-price carry on found (labels used for MEASUREMENT only)."""
import numpy as np, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
T = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks\tab_found.parquet")
T["dg"] = T.dte.clip(upper=4)
T["liv"] = np.log(T.iv_atm)
# T convention
for g in range(5):
    x = T[T.dg == g]
    print("dte", g, "sessions", x.day.nunique(), "T@5 %.6f T@344 %.6f" % (x[x.m == 5]["T"].mean(), x[x.m == 344]["T"].mean()),
          "ATM IV@5 %.3f" % x[x.m == 5].iv_atm.median())
# clock: ln iv(m) - ln iv(5) per session
ref = T[T.m == 5].set_index("day").liv
T["c"] = T.liv - T.day.map(ref)
T["tod"] = (T.m // 15) * 15
cl = T.groupby(["dg", "tod"]).c.mean().unstack(0)
print("\nIV clock: mean ln(iv/iv@09:20) by 15-min bucket (columns dte 0..4+)")
print((100 * cl).round(1).to_string())
# carry by bucket: the mean of CE and PE returns and its parts
for H in (15, 30, 60):
    for p in ("ret", "dl", "gm", "tt", "vv"):
        T[f"{p}_{H}"] = 0.5 * (T[f"{p}_CE_{H}"] + T[f"{p}_PE_{H}"])
T["tod30"] = (T.m // 30) * 30
for H in (15, 30, 60):
    print(f"\nCARRY over {H} min (mean of CE and PE, % of premium; parts delta, gamma, theta, vega) by 30-min bucket x dte")
    g = T.groupby(["dg", "tod30"])[[f"ret_{H}", f"dl_{H}", f"gm_{H}", f"tt_{H}", f"vv_{H}"]].mean() * 100
    g["n"] = T.groupby(["dg", "tod30"]).size()
    print(g.round(2).to_string())
