"""s04: R-019 (c20_9y: agree_same >= 7) and R-020 (c20_9s: agree_same >= 6) on the 13 sessions.
Frozen 9 Nov, found on replays of days up to 6 Nov: 9, 11, 12, 13, 16 Nov are days the rule never saw."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import book, shuffle_p, stats, lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 600)
OOS = ["2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16"]

df = lab.trades()
for b in ["c20_9x", "c20_9t", "c20_9v", "c20_9e", "c20_9h", "c20_9s", "c20_9y"]:
    g = df[df.book == b]
    print(f"{b}: {len(g)} trades; agree_same counts {g.w_agree_same.value_counts().sort_index().to_dict()}")

for b, line in (("c20_9y", 7), ("c20_9s", 6)):
    c = book(b)
    print(f"\n===== {b}: block when agree_same < {line} =====")
    t = c.groupby("w_agree_same").agg(n=("ret_pct", "size"), win=("win", "sum"), mean=("ret_pct", "mean"), s=("ret_pct", "sum"),
                                      days=("day", "nunique")).round(2)
    print(t)
    m = (c.w_agree_same < line).to_numpy()
    print("all 13 sessions:", stats(c, m), "shuffle p", shuffle_p(c.ret_pct, c.day, m))
    ins = ~c.day.isin(OOS).to_numpy()
    print("found-on days (19 Oct - 6 Nov):", stats(c[ins], m[ins]), "shuffle p", shuffle_p(c.ret_pct[ins], c.day[ins], m[ins]))
    print("days the rule never saw (9-16 Nov):", stats(c[~ins], m[~ins]), "shuffle p",
          shuffle_p(c.ret_pct[~ins], c.day[~ins], m[~ins]))
    print("blocked by day:")
    bb = c[m].groupby("day").agg(n=("ret_pct", "size"), win=("win", "sum"), s=("ret_pct", "sum")).round(1)
    aa = c.groupby("day").agg(n_all=("ret_pct", "size"), win_all=("win", "sum"), s_all=("ret_pct", "sum")).round(1)
    print(aa.join(bb).fillna(0))
    print("the blocked trades:")
    cols = ["day", "time_in", "rr", "strike", "ret_pct", "reason", "w_agree_same", "w_fam_busy", "w_fam_free", "w_held_same",
            "w_held_other", "w_n_today", "w_imp_age_min", "w_fires5_same", "w_mins_open"]
    cols = [x for x in cols if x in c.columns]
    print(c.loc[m, cols].to_string())
    print("official lab.veto_test:")
    lab.veto_test(lambda r, line=line: r["w_agree_same"] < line, books=[b])

# what makes agree_same < 7 on c20_9y: is a sibling busy (holding), or silent?
c = book("c20_9y")
print("\n===== what is behind agree_same < 7 on c20_9y =====")
print(pd.crosstab(c.w_agree_same, c.w_fam_busy))
# which siblings fired in the same second
sib = ["c20_9x", "c20_9t", "c20_9v", "c20_9e", "c20_9h", "c20_9s"]
for s in sib:
    o = df[df.book == s][["day", "trigger_t"]].assign(**{s: 1})
    c = c.merge(o.drop_duplicates(), on=["day", "trigger_t"], how="left")
    c[s] = c[s].fillna(0).astype(int)
c["n_sib_same_sec"] = c[sib].sum(axis=1)
print(pd.crosstab(c.w_agree_same, c.n_sib_same_sec))
low = c[c.w_agree_same < 7]
print("siblings NOT firing in c20_9y's second, on the 23 low-agreement trades:")
print((1 - low[sib]).sum().to_dict())
print(low[["day", "time_in", "ret_pct", "w_agree_same"] + sib].to_string())
