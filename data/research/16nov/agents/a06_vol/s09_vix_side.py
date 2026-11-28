"""s09: is the VIX move WITH or AGAINST the option bought? A put buyer wants spot down and fear up; a call buyer in an
up-move normally sees VIX fall. Split every book's trades by side (CE / PE) and by the sign of the VIX change, on
c20_9y, on the siblings and on every other family (book-day mean removed), and by day."""
import numpy as np
import pandas as pd
from common import slim, book, perm_returns

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 60)
df = slim()
df = df[~df.family.isin(["account", "raw", "apex"])].reset_index(drop=True)
df = df.assign(dm=df.ret_pct - df.groupby(["book", "day"]).ret_pct.transform("mean"))
grp = np.where(df.family.isin(["c20", "c20_twin"]), "c20 family", np.where(df.family == "control", "controls", "other families"))
df["grp"] = grp

for it in ("vix_chg5", "vix_chg15", "vix_chg30"):
    v = df["w_" + it].astype(float)
    print(f"\n===== {it}: mean ret % (n, winners share) | within-book-day mean")
    for g in ("c20 family", "other families", "controls"):
        for side in ("CE", "PE"):
            for nm, m in (("falling (< 0)", v < 0), ("flat/rising (>= 0)", v >= 0)):
                x = df[(df.grp == g) & (df.rr == side) & m]
                print(f"  {g:15s} {side} VIX {nm:18s}: {x.ret_pct.mean():+6.2f} (n {len(x):5d}, {100 * (x.ret_pct > 0).mean():3.0f} % win) | within {x.dm.mean():+5.2f}")

# the candidate: a PUT bought while VIX has fallen over the last five minutes
c = book("c20_9y")
P = perm_returns(c, 5000, 7)
r = c.ret_pct.to_numpy()
rows = []
for nm, m in (("PE and vix_chg5 < 0", (c.rr == "PE") & (c.w_vix_chg5 < 0)), ("PE and vix_chg5 < -0.02", (c.rr == "PE") & (c.w_vix_chg5 < -0.02)),
              ("PE and vix_chg15 < 0", (c.rr == "PE") & (c.w_vix_chg15 < 0)), ("PE and vix_chg30 < 0", (c.rr == "PE") & (c.w_vix_chg30 < 0)),
              ("CE and vix_chg5 > 0", (c.rr == "CE") & (c.w_vix_chg5 > 0)), ("CE and vix_chg15 > 0", (c.rr == "CE") & (c.w_vix_chg15 > 0)),
              ("CE and vix_chg5 < 0", (c.rr == "CE") & (c.w_vix_chg5 < 0)), ("PE and vix_chg5 > 0", (c.rr == "PE") & (c.w_vix_chg5 > 0)),
              ("VIX against (PE&fall or CE&rise), chg5", ((c.rr == "PE") & (c.w_vix_chg5 < 0)) | ((c.rr == "CE") & (c.w_vix_chg5 > 0))),
              ("VIX against (PE&fall or CE&rise), chg15", ((c.rr == "PE") & (c.w_vix_chg15 < 0)) | ((c.rr == "CE") & (c.w_vix_chg15 > 0)))):
    m = m.fillna(False).to_numpy().astype(bool)
    b = c[m]
    p = float((P[:, m].sum(axis=1) <= r[m].sum() + 1e-12).mean())
    rows.append(dict(cond=nm, n=len(b), days=b.day.nunique(), win=int((b.ret_pct > 0).sum()), lose=int((b.ret_pct <= 0).sum()), blk_sum=round(b.ret_pct.sum(), 1),
                     blk_mean=round(b.ret_pct.mean(), 2), kept_mean=round(c[~m].ret_pct.mean(), 2), p=round(p, 4)))
print("\nc20_9y:")
print(pd.DataFrame(rows).to_string(index=False))
print("conditions in this table:", len(rows))

m = ((c.rr == "PE") & (c.w_vix_chg5 < 0)).to_numpy()
print("\nc20_9y, 'PE and vix_chg5 < 0' by day:")
for d, g in c.groupby("day"):
    b = g[m[g.index]]
    print(f"  {d} dte {int(g.dte_in.iloc[0])}: blocked {len(b)} ({int((b.ret_pct > 0).sum())}W) {b.ret_pct.sum():+7.1f}   of {len(g)} trades {g.ret_pct.sum():+7.1f}")

# other families, per day and per family: PE trades with VIX falling against all other trades of the same book-day
o = df[df.grp == "other families"]
mo = ((o.rr == "PE") & (o.w_vix_chg5.astype(float) < 0)).to_numpy()
print("\nother families, 'PE and vix_chg5 < 0' (within-book-day): true", round(o.dm[mo].mean(), 2), "false", round(o.dm[~mo].mean(), 2), "n true", int(mo.sum()))
dd = []
for d, g in o.groupby("day"):
    mm = mo[o.index.get_indexer(g.index)]
    if mm.sum() >= 20:
        dd.append((d, g.dm[mm].mean() - g.dm[~mm].mean(), int(mm.sum())))
print("  by day (true - false):", "  ".join(f"{d[5:]} {x:+.1f} (n{n})" for d, x, n in dd))
v = np.array([x for _, x, _ in dd])
print("  days worse:", int((v < 0).sum()), "of", len(v), " mean", round(v.mean(), 2), " t", round(v.mean() / (v.std(ddof=1) / np.sqrt(len(v))), 2))
print("  by family:")
for fam, g in o.groupby("family"):
    mm = mo[o.index.get_indexer(g.index)]
    if mm.sum() >= 30:
        print(f"    {fam:10s} true {g.ret_pct[mm].mean():+5.2f} false {g.ret_pct[~mm].mean():+5.2f}  n true {int(mm.sum()):5d}  within {g.dm[mm].mean() - g.dm[~mm].mean():+5.2f}")
# only PUT trades: falling vs not (removes the plain put/call difference of each day)
op = o[o.rr == "PE"]
op = op.assign(dm2=op.ret_pct - op.groupby(["book", "day"]).ret_pct.transform("mean"))
f = (op.w_vix_chg5.astype(float) < 0)
print("\nother families, PUTS only, VIX falling vs not (mean removed per book-day among puts): true", round(op.dm2[f].mean(), 2), "false", round(op.dm2[~f].mean(), 2))
dd = [(d, g.dm2[f[g.index]].mean() - g.dm2[~f[g.index]].mean()) for d, g in op.groupby("day") if f[g.index].sum() >= 20 and (~f[g.index]).sum() >= 20]
v = np.array([x for _, x in dd])
print("  by day:", "  ".join(f"{d[5:]} {x:+.1f}" for d, x in dd), "| days worse", int((v < 0).sum()), "of", len(v), " t", round(v.mean() / (v.std(ddof=1) / np.sqrt(len(v))), 2))
