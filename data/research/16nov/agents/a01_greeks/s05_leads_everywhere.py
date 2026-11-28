"""s05: do the leads from c20_9y hold anywhere else?

(a) TIER 1 own-trade table on the other pool books and the twins (they share c20_9y's entry signal, so this is NOT
    independent confirmation: 71 of the pool's 120 distinct entries are taken by all five books).
(b) Replication on OTHER families (different entry signals, same market, same photograph): for each lead, the trades
    it would block against the trades it would keep, per family; day-level sign test (on how many days is the blocked
    mean below the kept mean) and the within-day shuffle p. One hypothesis per lead, direction fixed by c20_9y.
"""
import sys
import time
import numpy as np
import pandas as pd

t0 = time.time()
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk
import s04_tier1 as T1

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
d = gk.load()
print("load seconds", round(time.time() - t0, 1))

LEADS = ["range15 <= 35", "m_x10_rng15 >= 0.85", "opt_iv_chg5 <= -0.5", "opt_iv_chg5 <= -1.0", "prem_resp1 <= 0.9", "m_pstop_5 >= 0.4",
         "m_z10_15 >= 1.2", "m_p10_15 <= 0.20", "theta_pct >= 0.6", "e_iv_rv >= 3.0", "m_edge15_pct <= -6"]
GOOD = ["opt_iv_chg1 >= 0.3", "opt_iv_vs_atm >= 1.0", "opt_iv_chg5 >= 0.5", "po_up15 <= 0.85"]     # these looked like WINNER marks on c20_9y

# (a) the same list on the family's other books
print("\n(a) the leads on each c20 book and twin: n blocked / winners among them / blocked mean % / shuffle p")
rows = []
for b in gk.C20 + ["st15_c20_9y", "tp_c20_9y", "pm_c20_9y", "fx_c20_9y", "c20_8x", "c20_9e", "c20_9h", "conductor"]:
    y = d[d.book == b].reset_index(drop=True)
    ns = gk.namespace(y)
    r = {"book": b, "trades": len(y)}
    for e in LEADS + GOOD:
        st = gk.veto_stats(y, gk.block_mask(y, e, ns), n_perm=3000)
        r[e] = f"{st['n']}/{st['winners']}/{st['mean']:+.1f}/{st['p']:.2f}"
    rows.append(r)
print(pd.DataFrame(rows).set_index("book").T.to_string())
print("seconds", round(time.time() - t0, 1))

# (b) other families
fam = d[~d.family.isin(["account", "c20", "c20_twin", "raw", "apex", "control", "straddle"])].copy()
print("\n(b) other families: trades", len(fam), "books", fam.book.nunique())
out = []
for e in LEADS + GOOD:
    for f, g in list(fam.groupby("family")) + [("ALL OTHER", fam)]:
        g = g.reset_index(drop=True)
        m = gk.block_mask(g, e)
        if m.sum() < 20:
            continue
        ret = g.ret_pct.values
        days = g.day.values
        lower = higher = 0
        for dd in np.unique(days):
            ix = days == dd
            if (m & ix).sum() >= 3 and (~m & ix).sum() >= 3:
                if ret[m & ix].mean() < ret[~m & ix].mean():
                    lower += 1
                else:
                    higher += 1
        out.append({"lead": e, "family": f, "n": len(g), "blocked": int(m.sum()), "blk_days": int(pd.Series(days[m]).nunique()),
                    "blk_win": round(float((ret[m] > 0).mean()), 3), "kept_win": round(float((ret[~m] > 0).mean()), 3),
                    "blk_mean": round(float(ret[m].mean()), 2), "kept_mean": round(float(ret[~m].mean()), 2),
                    "days_blk_lower": lower, "days_blk_higher": higher})
o = pd.DataFrame(out)
print(o.to_string(index=False))
o.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a01_greeks\out_s05_families.csv", index=False)
print("seconds", round(time.time() - t0, 1))
