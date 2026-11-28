"""Fit the IV clock on FOUND only and freeze it in clock_found.json.
c[dte][m] = mean over found sessions of ln(ATM IV at minute m) - ln(mean ATM IV of minutes 5..9), by dte bucket
(0 expiry, 1, 2, 3, 4+), smoothed by a centred 9-minute mean of the per-minute averages. Also the mean-reversion
speed of the residual r(m) = ln iv(m) - ref - c(m):  r(m+H) - r(m) = -kappa_H * r(m) (day-clustered OLS, H = 15,30,60)."""
import json, numpy as np, pandas as pd
HERE = r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks"
A = pd.read_parquet(HERE + r"\atm_found.parquet")
A["dg"] = A.dte.clip(upper=4)
A["liv"] = np.log(A.iv_atm)
ref = A[(A.m >= 5) & (A.m <= 9)].groupby("day").liv.mean()
A["c0"] = A.liv - A.day.map(ref)
# robust: clip single-minute outliers at 5 sigma within the day
A = A.sort_values(["day", "m"]).reset_index(drop=True)
out = {"c": {}, "kappa": {}, "sd_r": {}}
for g in range(5):
    x = A[A.dg == g]
    cm = x.groupby("m").c0.median()
    cm = cm.reindex(range(375)).interpolate(limit_direction="both")
    cs = cm.rolling(9, center=True, min_periods=1).mean()
    cs = cs - cs.loc[5:9].mean()
    out["c"][str(g)] = [round(float(v), 5) for v in cs.to_numpy()]
A["c"] = [out["c"][str(g)][m] for g, m in zip(A.dg, A.m)]
A["r"] = A.c0 - A.c
for g in range(5):
    x = A[(A.dg == g)].copy()
    out["sd_r"][str(g)] = round(float(x[(x.m >= 15) & (x.m <= 340)].r.std()), 4)
    kk = {}
    for H in (15, 30, 60):
        x["rH"] = x.groupby("day").r.shift(-H)
        y = x[(x.m >= 15) & (x.m + H <= 370)].dropna(subset=["r", "rH"])
        b = np.polyfit(y.r, y.rH - y.r, 1)[0]
        kk[str(H)] = round(float(-b), 3)
    out["kappa"][str(g)] = kk
json.dump(out, open(HERE + r"\clock_found.json", "w"))
print("kappa", out["kappa"]); print("sd_r", out["sd_r"])
for g in range(5):
    c = out["c"][str(g)]
    print(g, " ".join(f"{m//60+9 + (15+m%60)//60}:{(15+m)%60:02d}={100*c[m]:+.1f}" for m in range(0, 375, 30)))
