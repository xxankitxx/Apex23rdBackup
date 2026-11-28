"""s05: an (almost) independent second sample for the pullback entry.
The c20 family and its twins share most trigger seconds with c20_9y, so "confirm on siblings" on the shared triggers is
the same trade counted twice. Here: every family trigger second that c20_9y did NOT trade (it was busy, or its own
vetoes refused it), one row per (day, trigger second, side), with the return of the first sibling in a fixed order.
Then the scan's leading conditions are applied to that disjoint sample with the lines FIXED from c20_9y."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import NUM, PRIOR, book, shuffle_p, stats, lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 600)

df = lab.trades()
bt = lab.books_table()
print(bt.columns.tolist())
fam = df[df.family.isin(["c20", "c20_twin"])]
print(fam.groupby(["family", "book"]).agg(n=("ret_pct", "size"), s=("ret_pct", "sum"), days=("day", "nunique")).round(1))

c = book("c20_9y")
key9y = set(zip(c.day, c.trigger_t.round(0), c.rr))
# fixed order: the pool books first, then the other c20 books, twins last (twins of c20_9y share its entries anyway)
order = ["c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_9e", "c20_9h"] + \
    sorted(b for b in fam.book.unique() if b not in ("c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_9e", "c20_9h"))
rows, seen = [], set()
for b in order:
    g = fam[fam.book == b]
    for _i, r in g.iterrows():
        k = (r.day, round(r.trigger_t, 0), r.rr)
        if k in key9y or k in seen:
            continue
        seen.add(k)
        rows.append(r)
sib = pd.DataFrame(rows).sort_values(["day", "trigger_t"]).reset_index(drop=True)
print(f"\ndisjoint family triggers (not traded by c20_9y): {len(sib)} on {sib.day.nunique()} days; winners {(sib.ret_pct > 0).sum()}, "
      f"mean {sib.ret_pct.mean():.2f}, sum {sib.ret_pct.sum():.1f}")
print(sib.book.value_counts().to_dict())
print(sib.groupby("day").agg(n=("ret_pct", "size"), win=("win", "sum"), s=("ret_pct", "sum")).round(1).T)
# how close in time is each disjoint trigger to a c20_9y trigger of the same day (a c20_9y trade 30 s earlier is no new evidence)
gap = []
for _i, r in sib.iterrows():
    tt = c.loc[c.day == r.day, "trigger_t"].to_numpy()
    gap.append(float(np.min(np.abs(tt - r.trigger_t))) if len(tt) else np.nan)
sib["gap_to_9y_s"] = gap
print("gap to the nearest c20_9y trigger, seconds: quartiles", np.nanquantile(sib.gap_to_9y_s, [0.1, 0.25, 0.5, 0.75]).round(0))
far = sib[sib.gap_to_9y_s > 120].reset_index(drop=True)
print(f"more than 2 minutes from any c20_9y trigger: {len(far)} trades on {far.day.nunique()} days, winners {(far.ret_pct > 0).sum()}, "
      f"mean {far.ret_pct.mean():.2f}")
sib.to_pickle(r"D:\ApexOptions\data\research\16nov\agents\a05_breadth\sib_disjoint.pkl")

# rank correlations: c20_9y vs the disjoint sample
rows = []
for it in NUM:
    a = pd.to_numeric(c["w_" + it], errors="coerce")
    b = pd.to_numeric(sib["w_" + it], errors="coerce")
    f = pd.to_numeric(far["w_" + it], errors="coerce")
    if a.nunique() < 2:
        continue
    rows.append({"item": it, "prior_bad": PRIOR.get(it),
                 "rho_9y": round(a.corr(c.ret_pct, method="spearman"), 3), "n_9y": int(a.notna().sum()),
                 "rho_sib": round(b.corr(sib.ret_pct, method="spearman"), 3) if b.nunique() > 1 else np.nan, "n_sib": int(b.notna().sum()),
                 "rho_far": round(f.corr(far.ret_pct, method="spearman"), 3) if f.nunique() > 1 else np.nan, "n_far": int(f.notna().sum())})
rc = pd.DataFrame(rows)
rc["same_sign"] = np.sign(rc.rho_9y) == np.sign(rc.rho_sib)
print("\n== rank correlation with the return: c20_9y, the disjoint sibling triggers, and those >2 min away ==")
print(rc.to_string())
print("items whose sign agrees between c20_9y and the disjoint sample:", int(rc.same_sign.sum()), "of", len(rc),
      "| correlation of the two columns of rho:", round(rc.rho_9y.corr(rc.rho_sib), 3))

# the scan's leading conditions, lines fixed from c20_9y, on the disjoint sample
CONDS = [("agree_same < 7 (R-019; on siblings the line is book-specific, see s04)", None),
         ("ep_n_cross < 7.6", lambda d: d.w_ep_n_cross < 7.6),
         ("ep_n_cross < 8", lambda d: d.w_ep_n_cross < 8),
         ("hw_at_ext30 < 0.055", lambda d: d.w_hw_at_ext30 < 0.055),
         ("hw_at_ext30 < 0.216", lambda d: d.w_hw_at_ext30 < 0.216),
         ("hw_at_ext30 < 0.326", lambda d: d.w_hw_at_ext30 < 0.326),
         ("flip_n15 < 16", lambda d: d.w_flip_n15 < 16),
         ("bn_minus_nifty60 < -0.01", lambda d: d.w_bn_minus_nifty60 < -0.01),
         ("breadth_net < -0.089", lambda d: d.w_breadth_net < -0.08908),
         ("breadth_dir < 0.4383", lambda d: d.w_breadth_dir < 0.4383),
         ("breadth_dir < 0.2781", lambda d: d.w_breadth_dir < 0.2781),
         ("lead1_move300 < -0.0888", lambda d: d.w_lead1_move300 < -0.0888),
         ("fires30_other < 22.7", lambda d: d.w_fires30_other < 22.71),
         ("hw_top3_share > 0.563", lambda d: d.w_hw_top3_share > 0.563),
         ("ep_first == ICICIBANK", lambda d: d.w_ep_first == "ICICIBANK"),
         ("ep_with == False", lambda d: d.w_ep_with == False),  # noqa: E712
         ("hw_n_with <= 3", lambda d: d.w_hw_n_with <= 3),
         ("lead3_agree <= 1", lambda d: d.w_lead3_agree <= 1),
         ("bn300 < 0", lambda d: d.w_bn300 < 0),
         ("fn300 < 0", lambda d: d.w_fn300 < 0)]
out = []
for name, fn in CONDS:
    if fn is None:
        continue
    for lab_, d in (("c20_9y", c), ("disjoint", sib), ("disjoint>2min", far)):
        m = fn(d).fillna(False).to_numpy(bool)
        s = stats(d, m)
        s.update(cond=name, sample=lab_, p=shuffle_p(d.ret_pct, d.day, m, n_perm=3000) if s["n"] else None)
        out.append(s)
o = pd.DataFrame(out)[["cond", "sample", "n", "days", "los", "win", "sum", "mean", "win_share", "kept_mean", "kept_wr", "p"]]
print("\n== leading conditions, lines fixed on c20_9y, re-tested on the disjoint sibling triggers ==")
print(o.to_string())
