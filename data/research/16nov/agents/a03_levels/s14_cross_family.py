"""s14: do the level-room conditions separate winners from losers in the OTHER books of the engine (different entries,
same 13 sessions)?  For every family: trades the condition would block against the rest, with the returns shuffled
inside each (book, day).  Accounts are left out (they copy books)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
df = lab.trades()
df = df[~df.family.isin(["account", "apex", "raw"])].reset_index(drop=True)
ce = (df.rr == "CE").to_numpy()
ext = np.where(ce, df.w_dist_hi.astype(float), df.w_dist_lo.astype(float))
need = 0.10 * df.w_premium.astype(float) / df.w_delta.astype(float).abs()
room = ext / need
piv = df.w_piv_next_ahead.astype(float) / need
dte = df.w_dte.astype(float)
near = np.fmin(room, piv.fillna(99.0))
conds = {"P1  room to day extreme < 0.5 x (all days)": (room < 0.5),
         "P1b room to day extreme < 0.75 x (all days)": (room < 0.75),
         "P1n room to day extreme < 1.0 x, normal days": (room < 1.0) & (dte > 0),
         "P2  normal days: nearer of extreme / pivot < 0.75 x": (near < 0.75) & (dte > 0),
         "PIV normal days: pivot ahead < 0.75 x": (piv < 0.75) & (dte > 0),
         "GAP normal days: with the opening gap": (df.w_gap_pts.astype(float) > 0) & (dte > 0)}
ok = np.isfinite(room.to_numpy(float))
print("trades", len(df), "with the items", int(ok.sum()), "books", df.book.nunique())
rng = np.random.default_rng(7)
r = df.ret_pct.to_numpy(float)
grp = df.groupby(["book", "day"]).indices
P = 1000
Rm = np.empty((len(df), P))
for idx in grp.values():
    idx = np.asarray(idx)
    if len(idx) == 1:
        Rm[idx, :] = r[idx][:, None]
    else:
        Rm[idx, :] = r[idx][np.argsort(rng.random((len(idx), P)), axis=0)]
fams = ["c20", "c20_twin", "spot", "t28", "lvl", "edge", "v1_grid", "fade", "fade_old", "thrust", "gen2_n", "gen2_p", "gen2_s", "straddle", "control"]
for name, m in conds.items():
    m = np.asarray(m.fillna(False) if hasattr(m, "fillna") else m, bool) & ok
    print("\n" + name)
    rows = []
    for f in fams + ["ALL but c20 / c20_twin"]:
        sel = (df.family == f).to_numpy() if f in fams else (~df.family.isin(["c20", "c20_twin"])).to_numpy()
        b = m & sel; k = (~m) & sel
        if b.sum() < 5:
            rows.append((f, int(sel.sum()), int(b.sum()), None, None, None, None, None, None)); continue
        S = (b.astype(float)) @ Rm
        p = float((S <= r[b].sum() + 1e-9).mean())
        rows.append((f, int(sel.sum()), int(b.sum()), int(df.day[b].nunique()), round(100 * (r[b] > 0).mean()), round(r[b].mean(), 2),
                     round(100 * (r[k] > 0).mean()), round(r[k].mean(), 2), round(p, 3)))
    print(pd.DataFrame(rows, columns=["family", "trades", "blocked", "days", "blk_win%", "blk_mean", "kept_win%", "kept_mean", "p_shuffle"]).to_string(index=False))
