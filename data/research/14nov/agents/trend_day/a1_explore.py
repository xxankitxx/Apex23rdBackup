import sys; sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\agents\trend_day')
import numpy as np, pandas as pd
import tdlib
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
L = tdlib.derive(tdlib.L)
print(L.shape, L.day.nunique(), "expiry days", L[L.exp].day.nunique())
for c in ("CE_L0", "PE_L0", "CE_L1", "PE_L1", "CE_L2", "PE_L2", "CE_L3", "PE_L3"):
    print(c, "normal", round(L.loc[~L.exp, c].mean(), 2), "expiry", round(L.loc[L.exp, c].mean(), 2) if c in L else None)
N = L[~L.exp & (L.m >= 60) & (L.m <= 330)].copy()
E = L[L.exp & (L.m >= 30) & (L.m <= 320)].copy()


def wt(df, lad="L0"):
    return np.where(df.sg > 0, df[f"CE_{lad}"], df[f"PE_{lad}"])


def ag(df, lad="L0"):
    return np.where(df.sg > 0, df[f"PE_{lad}"], df[f"CE_{lad}"])


for nm, df in (("NORMAL", N), ("EXPIRY", E)):
    print("\n==== ", nm, "trend-state grid: rows, days, with-trend mean (L0, L2), against mean (L0, L1)")
    out = []
    for r0 in (0.4, 0.55, 0.7, 0.9):
        for e0 in (0.5, 0.65, 0.8):
            for v0 in (0.0, 0.6, 0.85):
                s = df[(df.R >= r0) & (df.one.abs() >= e0) & (df.vabove60 * df.sg >= v0)]
                if len(s) < 50:
                    continue
                out.append(dict(r0=r0, e0=e0, v0=v0, rows=len(s), days=s.day.nunique(), w0=np.nanmean(wt(s)), w2=np.nanmean(wt(s, "L2")),
                                a0=np.nanmean(ag(s)), a1=np.nanmean(ag(s, "L1"))))
    print(pd.DataFrame(out).round(2).to_string(index=False))
    # by minute-of-day buckets: with-trend vs against in a mid setting
    s = df[(df.R >= 0.55) & (df.one.abs() >= 0.65)].copy()
    s["wt0"] = wt(s); s["ag0"] = ag(s); s["wt2"] = wt(s, "L2")
    s["hb"] = pd.cut(s.m, [0, 90, 150, 210, 270, 345])
    print(s.groupby("hb")[["wt0", "wt2", "ag0"]].agg(["mean", "count"]).round(2))
    # pullback depth inside trend state
    s["pb"] = np.where(s.sg > 0, s.hi - s.f, s.f - s.lo) / s.em15
    s["pbb"] = pd.cut(s.pb, [-0.01, 0.1, 0.3, 0.6, 1.0, 1.5, 3, 99])
    s["res"] = np.sign(s.mom300) == s.sg
    print(s.groupby(["pbb", "res"])[["wt0", "wt2"]].agg(["mean", "count"]).round(2))
    # heavyweight agreement
    if "hwb30" in s:
        s["hwa"] = pd.cut(s.hwb30 * s.sg, [-9, -0.1, 0.1, 0.3, 9])
        print(s.groupby("hwa")[["wt0", "wt2", "ag0"]].agg(["mean", "count"]).round(2))
    # range state fades: stretch of the 20-min move
    r = df[~((df.R >= 0.55) & (df.one.abs() >= 0.65))].copy()
    r["z"] = r.mom1200 / r.em
    r["fd0"] = np.where(r.z > 0, r.PE_L0, r.CE_L0); r["fd1"] = np.where(r.z > 0, r.PE_L1, r.CE_L1)
    r["fd3"] = np.where(r.z > 0, r.PE_L3, r.CE_L3) if "PE_L3" in r else np.nan
    r["zb"] = pd.cut(r.z.abs(), [0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 9])
    print("range-state fades by |20-min move|/em")
    print(r.groupby("zb")[["fd0", "fd1", "fd3"]].agg(["mean", "count"]).round(2))
    a = df.copy(); a["z"] = a.mom1200 / a.em
    a["fd0"] = np.where(a.z > 0, a.PE_L0, a.CE_L0)
    a["T"] = (a.R >= 0.55) & (a.one.abs() >= 0.65)
    a["zb"] = pd.cut(a.z.abs(), [0, 0.3, 0.45, 0.6, 9])
    print("all-state fades split by trend state")
    print(a.groupby(["T", "zb"]).fd0.agg(["mean", "count"]).round(2))
