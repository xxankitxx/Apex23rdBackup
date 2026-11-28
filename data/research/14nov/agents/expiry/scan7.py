"""scan 7 (found, expiry): the ungated momentum rule (the four-year index data shows no benefit from the realised-vol
gate), its exits, and the opening-range fade leg added to it (to isolate that leg)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\expiry")
import numpy as np, pandas as pd
import xlab
from gen_mom import make as mk, W_EXIT
from gen_xmom_orf import make as mko

A = ((10, 0.3),)
U = ((5, 0.3), (10, 0.3), (20, 0.45))
V = {
    "An_W": mk(A, rvmin=None),
    "An_W_noptrail": mk(A, rvmin=None, exits=dict(W_EXIT, ptrail=False)),
    "Un_W": mk(U, rvmin=None),
    "MOn_W_E": mko(A, rvmin=None, orf_exit={}),
    "MOUn_W_E": mko(U, rvmin=None, orf_exit={}),
}
out = xlab.evaluate_many(V, "found", note="scan7: ungated momentum (+/- OR fade) through arena.run_day, found split, expiry days",
                         save_trades=xlab.OUT + r"\scan7_found_trades.parquet")
xlab.show(out)
T = pd.read_parquet(xlab.OUT + r"\scan7_found_trades.parquet")
comp = lambda r: 100 * (np.prod(1 + np.asarray(r) / 100) - 1)
days = xlab.expiry_days("found")
for v, g in T.groupby("variant"):
    dd = g.groupby("day").ret.apply(comp).reindex(days).fillna(0.0)
    top = dd.sort_values(ascending=False)
    loo = [(dd.drop(d).mean() / (dd.drop(d).std(ddof=1) / np.sqrt(len(dd) - 1))) for d in days]
    print(v, "day_sum", round(dd.sum(), 1), "w/o best", round(dd.sum() - top.iloc[0], 1), "w/o best 2", round(dd.sum() - top.iloc[:2].sum(), 1),
          "LOO t min", round(min(loo), 2), "median", round(dd.median(), 1), "by minute-bucket", g.groupby(pd.cut(g.minute, [0, 90, 180, 270, 330])).ret.agg(["count", "mean"]).round(1).values.tolist())
