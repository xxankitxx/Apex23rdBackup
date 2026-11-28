"""greeks_select exploration on the FOUND split only, using gamma_rent's per-minute label table (read-only).
Labels (r_CE / r_PE = the harness outcome of buying at that decision second with the default ladder) are used to
STUDY conditional means; no rule reads them."""
import sys, datetime as dtm
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
import lab1s
T = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\gamma_rent\table_found.parquet")
meta = lab1s.meta()
def tmin(row_day, i):
    e = meta[row_day]["expiry"]
    t_exp = dtm.datetime.fromisoformat(e + "T15:30:00"); t0 = dtm.datetime.fromisoformat(row_day + "T09:15:00")
    return ((t_exp - t0).total_seconds() - i) / 60.0
T["Tm"] = [tmin(d, i) for d, i in zip(T.day, T.i)]
T["sig"] = T.ivr.where(T.ivr.notna() & (T.ivr > 0.03), T.ivm)
YEARMIN = 365 * 1440.0
T["P"] = 0.3989 * T.fs * T.sig * np.sqrt(T.Tm / YEARMIN)
T["th_pct"] = 100 / (2 * T.Tm)                 # theta % of premium per minute (ATM)
T["mv_min"] = T.fs * T.rv15 * np.sqrt(60 / (252 * 22500.0))   # realised 1-sigma move per minute, points
T["ER"] = 0.52 * 0.8 * T.mv_min / (T.P / (2 * T.Tm))            # delta * E|dF| / theta, per minute
T["rr"] = T.rv15 / T.sig
# fade direction
fs = T.groupby("day").fs
T["mom20"] = T.fs - fs.shift(20)
T["z20"] = T.mom20 / T.em
T["r_fade"] = np.where(T.mom20 > 0, T.r_PE, T.r_CE)
T["r_mom"] = np.where(T.mom20 > 0, T.r_CE, T.r_PE)
T["avg"] = (T.r_CE + T.r_PE) / 2
T["tod"] = T.m // 30
pd.set_option("display.width", 220)
for ex in (0, 1):
    x = T[T.exp == ex].copy()
    print("\n=== expiry" if ex else "\n=== normal", len(x))
    x["ERq"] = pd.qcut(x.ER, 5, labels=False, duplicates="drop")
    print(x.groupby("ERq")[["ER", "avg", "r_fade", "r_mom"]].mean().round(2))
    x["rrq"] = pd.qcut(x.rr, 5, labels=False, duplicates="drop")
    print(x.groupby("rrq")[["rr", "avg", "r_fade", "r_mom"]].mean().round(2))
    x["zq"] = pd.cut(x.z20.abs(), [0, .1, .2, .3, .4, .5, .6, .8, 5])
    g = x.groupby("zq")[["avg", "r_fade", "r_mom"]].mean().round(2); g["n"] = x.groupby("zq").size(); print(g)
    # fade by stretch x ER
    s = x[x.z20.abs() >= 0.3]
    s["ERq"] = pd.qcut(s.ER, 3, labels=False, duplicates="drop")
    g = s.groupby("ERq")[["ER", "r_fade", "r_mom"]].agg(["mean", "count"]).round(2); print(g)
T.to_parquet(r"D:\ApexOptions\data\research\14nov\agents\greeks_select\tab_found_greeks.parquet")
