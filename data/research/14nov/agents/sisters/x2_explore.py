"""sisters / x2 (found split only): beta-adjusted residual of Nifty against its sisters; fades conditioned on the
sisters; expiry-day relative strength. Uses x1_found_minutes.parquet."""
import os
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np, pandas as pd

X = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\sisters\x1_found_minutes.parquet")
X["sis1"] = 0.5 * (X.sis_ban1 + X.sis_fin1)
ok = X[["f_mom1", "sis_ban1", "sis_fin1"]].notna().all(1)
b = np.linalg.lstsq(np.c_[X.loc[ok, ["sis_ban1", "sis_fin1"]].to_numpy(), np.ones(ok.sum())], X.loc[ok, "f_mom1"].to_numpy(), rcond=None)[0]
print("pooled regression nifty1 ~ ban1 + fin1:", b.round(3))
bs = np.polyfit(X.loc[ok, "sis1"], X.loc[ok, "f_mom1"], 1)
print("nifty1 ~ sis1 (avg of the two):", bs.round(3), "R2", np.corrcoef(X.loc[ok, "sis1"], X.loc[ok, "f_mom1"])[0, 1] ** 2)

# per day residual paths. beta estimated causally: expanding within-day regression slope of nifty1 on sis1 (min 20 min),
# shrunk to the pooled slope
rows = []
for d, g in X.groupby("day", sort=True):
    g = g.copy()
    s = g.sis1.fillna(0.0).to_numpy(); n = g.f_mom1.fillna(0.0).to_numpy()
    cs, cn, css = np.cumsum(s * n), np.cumsum(s * s), None
    k = np.arange(1, len(s) + 1)
    beta = (np.cumsum(s * n) + 30 * bs[0] * np.median(s * s)) / (np.cumsum(s * s) + 30 * np.median(s * s))
    g["beta"] = beta
    e = n - beta * s                                    # nifty's own (idiosyncratic) 1-min move, beta known at t
    g["res1"] = e
    for W in (5, 15, 30, 60):
        g[f"res{W}"] = pd.Series(e).rolling(W, min_periods=max(3, W // 2)).sum().to_numpy()
    g["rescum"] = np.cumsum(e)
    g["sispath"] = np.cumsum(s)
    rows.append(g)
X = pd.concat(rows, ignore_index=True)


def ic(df, a, b_):
    o = df[a].notna() & df[b_].notna()
    return df.loc[o, a].rank().corr(df.loc[o, b_].rank()) if o.sum() > 200 else np.nan


for typ, sub in (("normal", X[~X.exp]), ("expiry", X[X.exp])):
    print(f"\n== {typ}: IC residual (nifty own move) vs forward nifty move ==")
    t = pd.DataFrame({f: {f"fw{h}": ic(sub, f, f"fw{h}") for h in (1, 5, 15, 30, 60)} for f in
                      ("res1", "res5", "res15", "res30", "res60", "rescum", "sispath", "f_from_open")}).T
    print(t.round(3).to_string())

# fades: nifty 15/30-min move >= z * em, then split by what the sisters did
print("\n== normal days: fade events (minute sampled, one per 15 min per side per day) ==")
sub = X[~X.exp].copy()
res = []
for Wm, col in ((15, "f_mom15"), (30, "f_mom30")):
    for z in (0.4, 0.5, 0.6):
        ev = []
        for d, g in sub.groupby("day"):
            last = {1: -999, -1: -999}
            for r in g.itertuples():
                mv = getattr(r, col); em = r.c_em
                if not (mv == mv and em == em and em > 0):
                    continue
                sg = 1 if mv >= z * em else (-1 if mv <= -z * em else 0)
                if sg and r.minute - last[sg] >= Wm:
                    last[sg] = r.minute
                    sis = getattr(r, f"sis_ban15") * 0.5 + getattr(r, "sis_fin15") * 0.5
                    ev.append(dict(day=d, minute=r.minute, sg=sg, mv=mv, em=em, sis15=sis, res=getattr(r, f"res{Wm}"),
                                   lead5=r.sis_lead5, sis5=0.5 * (r.sis_ban5 + r.sis_fin5), n5=r.f_mom5,
                                   fade15=-sg * r.fw15, fade30=-sg * r.fw30, fade60=-sg * r.fw60,
                                   y=(r.y_PE if sg > 0 else r.y_CE), ycont=(r.y_CE if sg > 0 else r.y_PE)))
        E = pd.DataFrame(ev)
        if not len(E):
            continue
        E["ratio"] = E.sg * E.res / E.em                       # nifty's own share of the stretch, in day sigmas
        E["sis_turn"] = E.sg * E.sis5 < 0                      # sisters already moving back over the last 5 min
        E["sis_lag"] = E.sg * E.lead5 < 0                      # sisters lagging nifty over the last 5 min
        for nm, m in (("all", np.ones(len(E), bool)), ("own>med", E.ratio > E.ratio.median()), ("own<=med", E.ratio <= E.ratio.median()),
                      ("sis_turn", E.sis_turn), ("no_turn", ~E.sis_turn), ("sis_lag5", E.sis_lag), ("sis_ahead5", ~E.sis_lag)):
            g = E[m]
            res.append(dict(W=Wm, z=z, cut=nm, n=len(g), days=g.day.nunique(), fade15=g.fade15.mean(), fade30=g.fade30.mean(),
                            fade60=g.fade60.mean(), y_fade=g.y.mean(), y_win=(g.y > 0).mean() * 100, y_cont=g.ycont.mean()))
print(pd.DataFrame(res).round(2).to_string(index=False))

# expiry: relcum / rescum / sispath sign vs fw30, by hour
print("\n== expiry: sign rule tests ==")
sub = X[X.exp].copy()
for f in ("relcum", "rescum", "sispath", "res30", "res60"):
    for h in (15, 30, 60):
        o = sub[f].notna() & sub[f"fw{h}"].notna()
        g = sub[o]
        s = np.sign(g[f])
        print(f"{f:8s} fw{h:<3d} mean(sign*fw) = {np.mean(s * g[f'fw{h}']):6.2f}  hit {100 * np.mean(s * g[f'fw{h}'] > 0):5.1f}  "
              f"by day: {g.assign(v=s * g[f'fw{h}']).groupby('day').v.mean().gt(0).mean() * 100:5.1f}% days up of {g.day.nunique()}")
X.to_parquet(r"D:\ApexOptions\data\research\14nov\agents\sisters\x2_found_minutes.parquet")
