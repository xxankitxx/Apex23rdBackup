"""s04: every spot book's own trades by a FEW coarse scenario splits chosen in advance.
Splits (7): day type (expiry / day before expiry / other), clock (morning <11:30, midday, afternoon >=13:30),
trend at the trigger two ways (er_day >= 0.10; regime label), with/against regime, VIX high/low (>= 16.5), rv_ratio >= 1.
Cell statistics: trades, days, win rate, mean and sum of ret_pct, days with a positive cell sum, sum without the best day.
"""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab
import pandas as pd, numpy as np, json
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50); pd.set_option("display.max_rows", 2000)
df = lab.trades()
s = df[df.family == "spot"].copy()
trig = s["trigger_t"].fillna(s["t_in"])
s["sod_trig"] = (trig + 19800) % 86400
s["daytype"] = np.where(s.expiry_day, "expiry", np.where(s.w_day_before_expiry.fillna(False).astype(bool), "day_before", "other"))
s["clock"] = np.where(s.sod_trig < 11.5 * 3600, "1_morning", np.where(s.sod_trig < 13.5 * 3600, "2_midday", "3_afternoon"))
s["trend_er"] = np.where(s.w_er_day.isna(), "na", np.where(s.w_er_day >= 0.10, "er_day>=.10", "er_day<.10"))
s["regime"] = s.w_regime.astype(str).replace({"DIRECTIONAL": "DIR/BRK", "BREAKOUT": "DIR/BRK", "RANGE": "RNG/COMP", "COMPRESSION": "RNG/COMP",
                                              "UNCERTAIN": "UNC/EXH/WARM", "EXHAUSTION": "UNC/EXH/WARM", "WARMING": "UNC/EXH/WARM"})
s["reg_with"] = s.w_regime_with.astype(str)
s["vix"] = np.where(s.w_vix >= 16.5, "vix>=16.5", "vix<16.5")
s["rvr"] = np.where(s.w_rv_ratio >= 1.0, "rv_ratio>=1", "rv_ratio<1")
SPLITS = ["daytype", "clock", "trend_er", "regime", "reg_with", "vix", "rvr"]
s.to_pickle("s04_spot.pkl")


def cell(g):
    bd = g.groupby("day").ret_pct.sum()
    return pd.Series({"n": len(g), "days": g.day.nunique(), "win": round(g.win.mean(), 2), "mean": round(g.ret_pct.mean(), 2),
                      "sum": round(g.ret_pct.sum(), 1), "days+": int((bd > 0).sum()), "noBest": round(bd.sum() - bd.max(), 1),
                      "worstDay": round(bd.min(), 1)})


BOOKS = ["spot_dc12_t12", "spot_dc12_t12_nolock", "spot_dc12_t12_1130", "spot_dc12_t12_r002", "spot_dc12_t12_first", "spot_dc12_t12_first_r003",
         "spot_ft_prem10", "spot_pb45", "spot_pb45_r002", "spot_dual", "spot_dual_rg", "spot_dual_lvl", "spot_orb45", "spot_orb45_r002",
         "spot_orb45_r003", "spot_orb45_r005"]
rows = []
for b in BOOKS:
    g = s[s.book == b]
    print(f"\n===== {b}: all  {cell(g).to_dict()}")
    for sp in SPLITS:
        t = g.groupby(sp).apply(cell, include_groups=False)
        print(t.to_string())
        for k, r in t.iterrows():
            rows.append(dict(book=b, split=sp, level=k, **r.to_dict()))
pd.DataFrame(rows).to_csv("s04_scenarios.csv", index=False)
print("\ncells:", len(rows))
