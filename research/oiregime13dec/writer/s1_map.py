"""13 Dec, writer angle, section 1: the moneyness map. Reads state.parquet, mmap.parquet, pmap.parquet (wbook.py).

    py -3.13 research/oiregime13dec/writer/s1_map.py      -> out_s1.txt
Descriptive only (no outcome is used), so discovery and held-back days are shown side by side, not tuned.
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.float_format", lambda v: f"{v:,.2f}")
st = pd.read_parquet(os.path.join(HERE, "state.parquet"))
zm = pd.read_parquet(os.path.join(HERE, "mmap.parquet"))
pm = pd.read_parquet(os.path.join(HERE, "pmap.parquet"))
CR = 1e7
ZL = ["<-3", "-3:-2", "-2:-1", "-1:-.5", "-.5:0", "0:.5", ".5:1", "1:2", "2:3", ">3"]
PL = ["<-500", "-500:-400", "-400:-300", "-300:-200", "-200:-100", "-100:0", "0:100", "100:200", "200:300", "300:400", "400:500", ">500"]
day0 = st.groupby("day").agg(T0=("T_years", "first"), exp=("expiry_day", "first"), disc=("disc", "first"))
day0["dte"] = np.round(day0.T0 * 365 - 0.26).astype(int)            # calendar days to expiry at the open
out = open(os.path.join(HERE, "out_s1.txt"), "w", encoding="utf-8")
def P(*a):
    print(*a); print(*a, file=out)

P("days by calendar days to expiry at the open:", day0.groupby("dte").size().to_dict())
P("\n== A. Book totals at 09:30 / 12:30 / 15:15, crore rupees, median over days, by days to expiry ==")
rows = []
for mnt in (15, 195, 360):
    x = st[st.minute == mnt].merge(day0[["dte"]], left_on="day", right_index=True)
    g = x.groupby("dte").agg(n=("day", "size"), worth_c=("worth_c", "median"), worth_p=("worth_p", "median"), intr_c=("intr_c", "median"),
                             intr_p=("intr_p", "median"), tv_c=("tv_c", "median"), tv_p=("tv_p", "median"), sig=("sig_rem", "median"),
                             qc=("quoted_share_c", "median"), qp=("quoted_share_p", "median"))
    for c in ("worth_c", "worth_p", "intr_c", "intr_p", "tv_c", "tv_p"):
        g[c] /= CR
    g.insert(0, "minute", mnt)
    rows.append(g)
P(pd.concat(rows).reset_index().sort_values(["dte", "minute"], ascending=[False, True]).to_string(index=False))

P("\n== B. Where the TIME VALUE sits: share of each side's time value by z-bin (z = ln(K/F)/(iv_atm sqrt T)), 12:30, mean over days ==")
x = zm[zm.minute == 195].merge(day0[["dte", "disc"]], left_on="day", right_index=True)
x["tot"] = x.groupby(["day", "side"]).tv.transform("sum")
x["sh"] = 100 * x.tv / x.tot
for s, nm in ((0, "CALLS"), (1, "PUTS")):
    t = x[x.side == s].pivot_table(index="dte", columns="zbin", values="sh", aggfunc="mean"); t.columns = ZL
    P(nm, "(per cent of the side's time value)"); P(t.sort_index(ascending=False).to_string())
P("\n== B2. The same split, discovery against held-back days (all days to expiry pooled, 12:30) ==")
for s, nm in ((0, "CALLS"), (1, "PUTS")):
    t = x[x.side == s].pivot_table(index="disc", columns="zbin", values="sh", aggfunc="mean"); t.columns = ZL
    P(nm); P(t.to_string())
P("\n== C. Open interest (crore UNITS x 1e-7 -> shown in lakh lots-equivalent? no: per cent of the side's OI count) by z-bin, 12:30 ==")
x["toi"] = x.groupby(["day", "side"]).oi.transform("sum"); x["osh"] = 100 * x.oi / x.toi
for s, nm in ((0, "CALLS"), (1, "PUTS")):
    t = x[x.side == s].pivot_table(index="dte", columns="zbin", values="osh", aggfunc="mean"); t.columns = ZL
    P(nm); P(t.sort_index(ascending=False).to_string())

P("\n== D. By POINTS from the forward: rupee worth (crore), 12:30, median over days; calls then puts ==")
y = pm[pm.minute == 195].merge(day0[["dte"]], left_on="day", right_index=True)
for s, nm in ((0, "CALLS"), (1, "PUTS")):
    for col in ("worth", "tv", "intr"):
        t = y[y.side == s].pivot_table(index="dte", columns="pbin", values=col, aggfunc="median") / CR; t.columns = PL
        P(nm, col); P(t.sort_index(ascending=False).to_string())

P("\n== E. Migration through the day: share of the side's TIME VALUE within |z| < 1, and the tv-weighted mean z, by minute ==")
zmid = np.array([-3.5, -2.5, -1.5, -0.75, -0.25, 0.25, 0.75, 1.5, 2.5, 3.5])
w = zm.merge(day0[["dte", "exp"]], left_on="day", right_index=True)
w = w[w.minute.isin([5, 60, 120, 195, 270, 330, 360, 372])]
w["zc"] = zmid[w.zbin.values]; w["in1"] = w.zbin.between(3, 6)
def f(g):
    return pd.Series(dict(in1=100 * g.tv[g.in1].sum() / max(g.tv.sum(), 1), zbar=(g.tv * g.zc).sum() / max(g.tv.sum(), 1), tv_cr=g.tv.sum() / CR))
r = w.groupby(["exp", "side", "day", "minute"]).apply(f).reset_index().groupby(["exp", "side", "minute"])[["in1", "zbar", "tv_cr"]].mean()
P(r.unstack("minute").to_string())

P("\n== F. Time value burned over the session (crore): tv at 15:25 minus tv at 09:20, by days to expiry, mean over days ==")
a = st[st.minute == 5].set_index("day"); b = st[st.minute == 370].set_index("day")
dd = pd.DataFrame(dict(dte=day0.dte, d_tv_c=(b.tv_c - a.tv_c) / CR, d_tv_p=(b.tv_p - a.tv_p) / CR, d_oi_c=100 * (b.oi_c / a.oi_c - 1), d_oi_p=100 * (b.oi_p / a.oi_p - 1),
                       tv0_c=a.tv_c / CR, tv0_p=a.tv_p / CR))
P(dd.groupby("dte").mean().sort_index(ascending=False).to_string())
out.close()
