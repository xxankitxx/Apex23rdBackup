"""s14: the straddle-spike state as a scenario for ADMITTING other books (a by-product; the admission agents own this).
(1) a proper clustered test: one row per distinct entry (day, side, 2-minute slot) of a family, within-day shuffle.
(2) is in s14b_spike_admit.py."""
import time
import numpy as np
import pandas as pd
from common import lab, slim

T0 = time.time()
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600)
df = slim()
df = df[~df.family.isin(["account", "raw", "apex", "control"])].reset_index(drop=True)
print("(1) distinct entries, 'strad_excess > 5' against the rest, shuffled inside each day (5,000 times)")
rng = np.random.default_rng(7)
for fams in (["t28"], ["lvl"], ["spot"], ["edge"], ["t28", "lvl", "spot", "edge"], ["gen2_n", "gen2_p", "gen2_s"], ["fade", "fade_old"], ["v1_grid"], ["c20"]):
    g = df[df.family.isin(fams)].copy()
    g["slot"] = (g.trigger_t // 120).astype(int)
    e = g.groupby(["day", "rr", "slot"]).agg(ret=("ret_pct", "mean"), ex=("w_strad_excess", "mean"), n=("book", "nunique")).reset_index()
    m = (e.ex > 5).fillna(False).to_numpy()
    b, k = e[m], e[~m]
    obs = b.ret.sum()
    groups = [(x.ret.to_numpy(), int(m[x.index].sum())) for _, x in e.groupby("day")]
    hits = 0
    for _ in range(5000):
        s = 0.0
        for vals, kk in groups:
            if kk:
                s += rng.choice(vals, kk, replace=False).sum()
        hits += s <= obs + 1e-12
    print(f"  {'+'.join(fams):22s}: entries {len(e):4d}; spike {len(b):3d} on {b.day.nunique():2d} days, {int((b.ret > 0).sum()):3d}W, mean {b.ret.mean():+5.2f} | "
          f"rest {len(k):4d}, {100 * (k.ret > 0).mean():3.0f} % W, mean {k.ret.mean():+5.2f} | spike win {100 * (b.ret > 0).mean():3.0f} % | shuffle p {hits / 5000:.4f}")

print("part (2) is in s14b_spike_admit.py")
