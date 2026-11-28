"""scan 5 (found, expiry): momentum + opening-range fade through arena.run_day."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\expiry")
import numpy as np, pandas as pd
import xlab
from gen_xmom_orf import make

A = ((10, 0.3),)
U = ((5, 0.3), (10, 0.3), (20, 0.45))
V = {
    "MO_W_W": make(A),
    "MO_W_E": make(A, orf_exit={}),
    "MO_W_W_am": make(A, orf_until=89),
    "MOU08_W_W": make(U, rvmin=0.8),
    "MOU08_W_E": make(U, rvmin=0.8, orf_exit={}),
}
out = xlab.evaluate_many(V, "found", note="scan5: gen_xmom_orf variants through arena.run_day, found split, expiry days",
                         save_trades=xlab.OUT + r"\scan5_found_trades.parquet")
xlab.show(out)
T = pd.read_parquet(xlab.OUT + r"\scan5_found_trades.parquet")
comp = lambda r: 100 * (np.prod(1 + np.asarray(r) / 100) - 1)
pd.set_option("display.width", 250)
print(T.pivot_table(index="day", columns="variant", values="ret", aggfunc=comp).round(1).to_string())
print(T.groupby(["variant", T.tag.str.split("_").str[-1]]).ret.agg(["count", "mean", lambda r: (r > 0).mean()]).round(2).to_string())
