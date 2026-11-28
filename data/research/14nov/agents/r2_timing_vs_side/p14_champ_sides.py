"""pass 14 (diagnostic for F2, after its single judged / window run): at the champion's OWN taken entry seconds (the
cached champion trades), both sides' single-trade results (arena.run_day) - so the champion's side, a coin, the flip
and the 60-minute fade are compared at identical seconds on every split (found from pass 1)."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work"); sys.path.insert(0, r"D:/ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena
C = arena.champion_trades()
out = []; t0 = time.time()
for sp in ("judged", "window"):
    days = [d for d in arena.sessions(sp) if d in set(C.day)]
    for n, d in enumerate(days):
        ctx = arena.context(d)
        if ctx is None:
            continue
        typ = "expiry" if ctx["D"]["dte0"] else "normal"
        m60 = ctx["X"]["mom3600"]
        for t in C[C.day == d].itertuples():
            s = int(t.i_in) - 1
            r = dict(split=sp, day=d, typ=typ, i=s, champ_side=t.side, champ_ret=t.ret, mom60=m60[s])
            for side in ("CE", "PE"):
                u = arena.run_day(ctx, [(s, side, "x")])
                r["ret_" + side] = u[0]["ret"] if u else np.nan
            out.append(r)
        if n % 20 == 0:
            print(sp, n, len(days), d, round(time.time() - t0), flush=True)
J = pd.DataFrame(out)
J.to_parquet(os.path.join(HERE, "champ_sides_judged_window.parquet"))
F = pd.read_parquet(os.path.join(HERE, "champ_found.parquet")).rename(columns={"mom60": "mom60"})
F = F.assign(split="found")[["split", "day", "typ", "i", "champ_side", "champ_ret", "mom60", "ret_CE", "ret_PE"]]
X = pd.concat([F, J], ignore_index=True).dropna(subset=["ret_CE", "ret_PE"])
X["coin"] = (X.ret_CE + X.ret_PE) / 2
X["flip"] = np.where(X.champ_side == "CE", X.ret_PE, X.ret_CE)
X["champ1"] = np.where(X.champ_side == "CE", X.ret_CE, X.ret_PE)
f60 = np.where(~np.isfinite(X.mom60) | (X.mom60 == 0), X.champ_side, np.where(X.mom60 > 0, "PE", "CE"))
X["fade60"] = np.where(f60 == "CE", X.ret_CE, X.ret_PE)
rows = []
for (sp, typ), g in X.groupby(["split", "typ"], sort=False):
    dm = (g.fade60 - g.coin).groupby(g.day).mean()
    rows.append(dict(split=sp, days=typ, n=len(g), sessions=g.day.nunique(), champion=round(g.champ1.mean(), 2), coin=round(g.coin.mean(), 2),
                     flip=round(g.flip.mean(), 2), fade60=round(g.fade60.mean(), 2), fade60_minus_coin=round((g.fade60 - g.coin).mean(), 2),
                     t_day=round(dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm))), 2), fade60_hit_vs_other=round(100 * (g.fade60 > np.where(g.fade60 == g.ret_CE, g.ret_PE, g.ret_CE)).mean(), 1)))
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "champ_sides_summary.csv"), index=False)
print(R.to_string(index=False))
