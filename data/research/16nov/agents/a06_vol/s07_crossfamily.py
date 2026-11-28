"""s07: two-stage test. Stage 1 looks ONLY at the books of other families (not c20, not its twins, not the controls):
which of the 411 volatility conditions mark worse results for option buyers in general, after removing each book-day's
own mean, judged across days (the day is the independent unit). Stage 2 takes the ten worst from stage 1 and tests
them on c20_9y with the within-day shuffle. The multiplicity of stage 2 is 10, not 411.
Also a family-by-condition table for a few plain conditions (for the agents who look at admitting other books)."""
import numpy as np
import pandas as pd
from common import slim, book, conditions, perm_returns, describe, NUMERIC, CATEG

pd.set_option("display.width", 280); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 60)
df = slim()
c = book("c20_9y")
o = df[~df.family.isin(["c20", "c20_twin", "control", "raw", "apex", "account"])].reset_index(drop=True)
o = o.assign(dm=o.ret_pct - o.groupby(["book", "day"]).ret_pct.transform("mean"))
print("other families:", o.book.nunique(), "books,", len(o), "trades,", o.day.nunique(), "days; mean ret", round(o.ret_pct.mean(), 2))
conds = conditions(c)                                     # thresholds = c20_9y's own quantiles, the same list as s03


def mask_on(d, it, op, th):
    s = d["w_" + it]
    if op == "==":
        return (s == th).fillna(False).to_numpy().astype(bool)
    s = pd.to_numeric(s, errors="coerce").astype(float)
    return ((s < th) if op == "<" else (s > th)).fillna(False).to_numpy()


days = sorted(o.day.unique())
day_idx = {d: np.where(o.day.to_numpy() == d)[0] for d in days}
dm = o.dm.to_numpy()
rows = []
for label, it, op, th, cm in conds:
    m = mask_on(o, it, op, th)
    dd = []
    for d in days:
        ix = day_idx[d]
        mt = m[ix]
        if mt.sum() >= 20 and (~mt).sum() >= 20:
            dd.append(dm[ix][mt].mean() - dm[ix][~mt].mean())
    if len(dd) < 8:
        continue
    dd = np.array(dd)
    t = dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if dd.std(ddof=1) > 0 else 0.0
    rows.append(dict(cond=label, item=it, op=op, th=th, oth_n_true=int(m.sum()), oth_days=len(dd), oth_diff=round(float(dd.mean()), 2),
                     oth_days_worse=int((dd < 0).sum()), oth_t=round(float(t), 2)))
S1 = pd.DataFrame(rows)
print("stage 1: conditions with >= 8 usable days:", len(S1))
print("stage-1 t distribution: share with t <= -2.18 (5 % two-sided at 12 df):", round(float((S1.oth_t <= -2.18).mean()), 3),
      "; t >= +2.18:", round(float((S1.oth_t >= 2.18).mean()), 3))
top = S1.sort_values("oth_t").head(10).copy()
P = perm_returns(c, 5000, 7)
r = c.ret_pct.to_numpy()
out = []
for _, row in top.iterrows():
    m = mask_on(c, row["item"], row["op"], row["th"])
    d = describe(m, c)
    p = float((P[:, m].sum(axis=1) <= r[m].sum() + 1e-12).mean()) if m.any() else np.nan
    out.append(dict(c20_n=d["n"], c20_days=d["days"], c20_win=d["win"], c20_lose=d["lose"], c20_blk_sum=d["sum"], c20_blk_mean=d["mean"],
                    c20_kept_mean=round(float(c[~m].ret_pct.mean()), 2), c20_p=round(p, 4)))
top = pd.concat([top.reset_index(drop=True).drop(columns=["item", "op", "th"]), pd.DataFrame(out)], axis=1)
print("\nstage 2: the ten conditions that are worst for OTHER families, tested on c20_9y (Bonferroni level 0.005):")
print(top.to_string(index=False))
best = S1.sort_values("oth_t").tail(10)
print("\nfor scale, the ten conditions that are BEST for other families (buyer does better when true):")
print(best.drop(columns=["item", "op", "th"]).to_string(index=False))
S1.to_csv(__file__.replace("s07_crossfamily.py", "crossfamily_stage1.csv"), index=False)

# family table for plain conditions
PLAIN = [("vix_chg5", "<", 0), ("vix_chg15", "<", -0.05), ("strad_chg5", "<", 0), ("atm_iv_chg5", "<", 0), ("opt_iv_chg5", "<", 0),
         ("atm_iv_day_pos", "<", 0.2), ("range_vs_strad", ">", 1), ("range_vs_norm", ">", 1), ("day_move_vs_strad", ">", 0.5),
         ("squeeze", "<", 0.5), ("rv5_vs_norm", "<", 1), ("e_iv_rv", ">", 3), ("vix_spot_same5", "==", True), ("jump_z", ">", 3)]
allb = df[~df.family.isin(["account", "raw", "apex"])].reset_index(drop=True)
allb = allb.assign(dm=allb.ret_pct - allb.groupby(["book", "day"]).ret_pct.transform("mean"))
print("\n\nmean ret % when the condition is TRUE / FALSE, by family (n true); within = true - false after removing each book-day's mean")
for it, op, th in PLAIN:
    m = mask_on(allb, it, op, th)
    t = allb.assign(m=m)
    g = t.groupby("family")
    line = []
    for fam, x in g:
        a, b = x[x.m], x[~x.m]
        if len(a) >= 30 and len(b) >= 30:
            line.append(f"{fam} {a.ret_pct.mean():+.1f}/{b.ret_pct.mean():+.1f} (n {len(a)}, within {a.dm.mean() - b.dm.mean():+.1f})")
    print(f"\n{it} {op} {th}:\n   " + "\n   ".join(line))
