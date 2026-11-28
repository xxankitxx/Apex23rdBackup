"""sisters / x1: found split only. Does the sister block (BANKNIFTY, FINNIFTY futures, minute bars) predict the Nifty
future's next h minutes, and the champion-ladder option outcome (y_CE / y_PE, model price, normal ladder)?
Reads only hist_wx/feat (the per-minute inputs) -- forward moves come from f_from_open (fs at later minutes)."""
import os, glob, sys
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np, pandas as pd

FE = r"D:\ApexOptions\data\research\hist_wx\feat"
A, B = "2026-05-07", "2026-10-16"
fs = sorted(p for p in glob.glob(os.path.join(FE, "*.parquet")) if A <= os.path.basename(p)[:10] <= B)
rows = []
for p in fs:
    M = pd.read_parquet(p)
    f = M.f_from_open.to_numpy()
    for h in (1, 5, 15, 30, 60):
        fw = np.full(len(f), np.nan); fw[:-h] = f[h:] - f[:-h]
        M[f"fw{h}"] = fw
    # relative path since open: cumulative (sister 1-min move - nifty 1-min move)
    for s in ("ban", "fin"):
        d = (M[f"sis_{s}1"] - M.f_mom1).fillna(0.0).to_numpy()
        M[f"rel_{s}_cum"] = np.cumsum(d)
        M[f"rel_{s}30"] = pd.Series(d).rolling(30, min_periods=20).sum().to_numpy()
        M[f"rel_{s}60"] = pd.Series(d).rolling(60, min_periods=40).sum().to_numpy()
    M["rel30"] = 0.5 * (M.rel_ban30 + M.rel_fin30)
    M["rel60"] = 0.5 * (M.rel_ban60 + M.rel_fin60)
    M["relcum"] = 0.5 * (M.rel_ban_cum + M.rel_fin_cum)
    M["sis_mv5"] = 0.5 * (M.sis_ban5 + M.sis_fin5)
    M["sis_mv15"] = 0.5 * (M.sis_ban15 + M.sis_fin15)
    M["bf_div5"] = M.sis_ban5 - M.sis_fin5
    M["bf_div15"] = M.sis_ban15 - M.sis_fin15
    rows.append(M)
X = pd.concat(rows, ignore_index=True)
X["exp"] = X.c_dte == 0
print("sessions", len(fs), "rows", len(X), "expiry rows", int(X.exp.sum()))

# 0. alignment check: contemporaneous vs lagged correlation of sister 1-min move with nifty 1-min move
for lagk in (-2, -1, 0, 1, 2):
    c = []
    for d, g in X.groupby("day"):
        a = g.sis_ban1.to_numpy(); b = g.f_mom1.to_numpy()
        if lagk > 0:
            a, b = a[:-lagk], b[lagk:]          # sister earlier, nifty later
        elif lagk < 0:
            a, b = a[-lagk:], b[:lagk]
        ok = np.isfinite(a) & np.isfinite(b)
        if ok.sum() > 50:
            c.append(np.corrcoef(a[ok], b[ok])[0, 1])
    print(f"corr(ban1[t], nifty1[t+{lagk}]) = {np.mean(c):.3f}")

feats = ["sis_lead1", "sis_lead5", "sis_lead15", "rel30", "rel60", "relcum", "sis_mv5", "sis_mv15", "bf_div5", "bf_div15",
         "hw_lead5", "hw_lead15", "f_mom5", "f_mom15"]


def ic(df, a, b):
    ok = df[a].notna() & df[b].notna()
    if ok.sum() < 200:
        return np.nan
    return df.loc[ok, a].rank().corr(df.loc[ok, b].rank())


for typ, sub in (("normal", X[~X.exp]), ("expiry", X[X.exp])):
    print(f"\n=== {typ}: rank IC of feature vs forward nifty move (pooled minutes) ===")
    t = pd.DataFrame({f: {f"fw{h}": ic(sub, f, f"fw{h}") for h in (1, 5, 15, 30, 60)} for f in feats}).T
    print(t.round(3).to_string())

# tail conditional means: top / bottom decile of each feature, forward moves and option outcomes
print("\n=== normal days: tails (deciles by feature) -> mean forward move (pts) and y_CE / y_PE (%) ===")
sub = X[~X.exp].copy()
out = []
for f in feats:
    s = sub[f]
    q1, q9 = s.quantile(0.1), s.quantile(0.9)
    for nm, m in (("lo", s <= q1), ("hi", s >= q9)):
        g = sub[m]
        out.append(dict(feat=f, tail=nm, n=len(g), fw5=g.fw5.mean(), fw15=g.fw15.mean(), fw30=g.fw30.mean(), fw60=g.fw60.mean(),
                        yCE=g.y_CE.mean(), yPE=g.y_PE.mean(), days=g.day.nunique()))
print(pd.DataFrame(out).round(2).to_string(index=False))

# by time of day: IC of sis_lead5 / rel30 vs fw15 in hour buckets
print("\n=== normal days: IC vs fw15 by hour bucket ===")
sub["hb"] = (sub.minute // 60)
t = {}
for f in ("sis_lead5", "sis_lead15", "rel30", "rel60", "relcum", "f_mom15"):
    t[f] = {int(h): ic(g, f, "fw15") for h, g in sub.groupby("hb")}
print(pd.DataFrame(t).round(3).to_string())
X.to_parquet(r"D:\ApexOptions\data\research\14nov\agents\sisters\x1_found_minutes.parquet")
