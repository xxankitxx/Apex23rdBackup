"""s07: the one pair that came out of s06, looked at hard:
    BLOCK when breadth900_dir < 0.5 and hw_at_ext30 < 0.05
("over 15 minutes less than half of the heavyweight weight moved the trade's way, and (almost) none of that weight
sits at its own 30-minute extreme on the trade's side").  Buckets, line sensitivity, by-day, the blocked trades,
each c20 book, the disjoint sibling triggers, and the other families."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import book, shuffle_p, stats, lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 260)
pd.set_option("display.max_rows", 600)

c = book("c20_9y")
sib = pd.read_pickle(r"D:\ApexOptions\data\research\16nov\agents\a05_breadth\sib_disjoint.pkl")
df = lab.trades()


def blk(d, a=0.5, b=0.05):
    return ((d.w_breadth900_dir < a) & (d.w_hw_at_ext30 < b)).fillna(False).to_numpy(bool)


# 1. the two items as buckets on c20_9y
c["b900"] = np.where(c.w_breadth900_dir < 0.5, "b900<0.5", "b900>=0.5")
c["ext"] = pd.cut(c.w_hw_at_ext30, [-0.01, 0.05, 0.2, 0.4, 1.0], labels=["ext<0.05", "0.05-0.2", "0.2-0.4", ">=0.4"])
t = c.groupby(["b900", "ext"], observed=True).agg(n=("ret_pct", "size"), win=("win", "sum"), mean=("ret_pct", "mean"),
                                                  s=("ret_pct", "sum"), days=("day", "nunique"), big=("ret_pct", lambda x: int((x > 30).sum())),
                                                  stops=("ret_pct", lambda x: int((x <= -12).sum()))).round(2)
print("== c20_9y by the two items (big = trades above +30 %, stops = at or below -12 %) ==")
print(t)

# 2. line sensitivity
print("\n== line sensitivity on c20_9y: n blocked / losers / winners / sum / shuffle p ==")
rows = []
for a in (0.40, 0.45, 0.50, 0.55, 0.60, 0.70, 1.01):
    for b in (0.001, 0.03, 0.05, 0.10, 0.15, 0.22, 1.01):
        m = blk(c, a, b)
        s = stats(c, m)
        if s["n"] == 0:
            continue
        rows.append({"b900<": a, "ext<": b, "n": s["n"], "days": s["days"], "los": s["los"], "win": s["win"], "sum": s["sum"], "mean": s["mean"],
                     "p": round(shuffle_p(c.ret_pct, c.day, m, n_perm=3000), 4)})
print(pd.DataFrame(rows).to_string())

# 3. by day and the blocked trades
m = blk(c)
print("\n== the blocked c20_9y trades ==")
print(c.loc[m, ["day", "time_in", "rr", "strike", "entry", "ret_pct", "reason", "w_breadth900_dir", "w_hw_at_ext30", "w_breadth_dir",
                "w_hw_n_with", "w_ep_with", "w_mins_open", "w_dte"]].to_string())
print("official lab.veto_test on c20_9y:")
v = lab.veto_test(lambda r: (r["w_breadth900_dir"] < 0.5) and (r["w_hw_at_ext30"] < 0.05), books=["c20_9y"])
print(v["blocked_by_day"])
print("early days (19 Oct - 4 Nov) vs late days (6 - 16 Nov):")
early = (c.day <= "2026-11-04").to_numpy()
print("  early:", stats(c[early], m[early]), "p", shuffle_p(c.ret_pct[early], c.day[early], m[early]))
print("  late :", stats(c[~early], m[~early]), "p", shuffle_p(c.ret_pct[~early], c.day[~early], m[~early]))
print("expiry days vs the rest:")
ex = c.day.isin(lab.EXPIRY).to_numpy()
print("  expiry:", stats(c[ex], m[ex]))
print("  normal:", stats(c[~ex], m[~ex]))

# 4. every c20 book and twin on its own trades (shared triggers: NOT independent evidence, only a consistency check)
print("\n== each c20 book / twin, own trades ==")
rows = []
for b in ["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_9e", "c20_9h", "c20_8x", "tp_c20_9y", "st15_c20_9y", "fx_c20_9y", "pm_c20_9y"]:
    d = book(b)
    mm = blk(d)
    s = stats(d, mm)
    s.update(book=b, trades=len(d), p=round(shuffle_p(d.ret_pct, d.day, mm, n_perm=3000), 4))
    rows.append(s)
print(pd.DataFrame(rows)[["book", "trades", "n", "days", "los", "win", "sum", "mean", "win_share", "kept_mean", "kept_wr", "p"]].to_string())

# 5. the disjoint sibling triggers
ms = blk(sib)
print("\n== the disjoint sibling triggers (s05) ==")
print(stats(sib, ms), "p", shuffle_p(sib.ret_pct, sib.day, ms))
print(sib.loc[ms, ["day", "time_in", "book", "rr", "ret_pct", "w_breadth900_dir", "w_hw_at_ext30", "gap_to_9y_s"]].to_string())

# 6. other families: the same condition on every book's own trades, summed by family (one family = many books that
#    often fire together, so the p-value there is NOT trustworthy; the direction is what matters)
print("\n== other families (all their books pooled) ==")
rows = []
for fam, g in df[~df.family.isin(["account", "c20", "c20_twin", "raw", "apex"])].groupby("family"):
    g = g.reset_index(drop=True)
    mm = blk(g)
    s = stats(g, mm)
    if s["n"] == 0:
        rows.append({"family": fam, "trades": len(g), "n": 0})
        continue
    # day-level: mean return of blocked minus kept, on days that have both
    dd = []
    for _d, x in g.assign(m=mm).groupby("day"):
        if x.m.any() and (~x.m).any():
            dd.append(x.ret_pct[x.m].mean() - x.ret_pct[~x.m].mean())
    s.update(family=fam, trades=len(g), all_mean=round(g.ret_pct.mean(), 2), days_blocked_worse=sum(v < 0 for v in dd), days_both=len(dd))
    rows.append(s)
print(pd.DataFrame(rows)[["family", "trades", "all_mean", "n", "days", "los", "win", "mean", "win_share", "kept_mean", "days_blocked_worse",
                          "days_both"]].to_string())
