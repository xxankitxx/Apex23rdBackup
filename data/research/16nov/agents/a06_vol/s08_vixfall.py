"""s08: the one theme that kept coming up for c20_9y: entries taken while India VIX has been FALLING.
Threshold grid, CE/PE split (a pullback in a down-move is a bounce, so VIX falls for the PE buyer by construction),
expiry / other days, by day, the trades themselves, and what the other families say (stage-1 table of s07)."""
import numpy as np
import pandas as pd
from common import book, perm_returns, describe, day_stats

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 60)
c = book("c20_9y")
P = perm_returns(c, 5000, 7)
r = c.ret_pct.to_numpy()


def line(label, m, sub=None):
    d = describe(m, c)
    p = float((P[:, m].sum(axis=1) <= r[m].sum() + 1e-12).mean()) if m.any() else np.nan
    return dict(cond=label, n=d["n"], days=d["days"], win=d["win"], lose=d["lose"], blk_sum=d["sum"], blk_mean=d["mean"], kept_sum=d["kept_sum"], p=round(p, 4))


rows = []
for it in ("vix_chg5", "vix_chg15", "vix_chg30"):
    s = c["w_" + it].astype(float)
    for th in (0, -0.02, -0.03, -0.05, -0.07, -0.10, -0.15):
        rows.append(line(f"{it} < {th}", (s < th).fillna(False).to_numpy()))
print(pd.DataFrame(rows).to_string(index=False))
print("\nthresholds tried in this grid:", len(rows))

v15 = c.w_vix_chg15.astype(float)
v5 = c.w_vix_chg5.astype(float)
exp = (c.dte_in == 0).to_numpy()
ce = (c.rr == "CE").to_numpy()
rows = []
for nm, base in (("vix_chg15 < -0.05", (v15 < -0.05).to_numpy()), ("vix_chg5 < -0.03", (v5 < -0.03).to_numpy()), ("vix_chg5 < 0", (v5 < 0).to_numpy())):
    for sub_nm, sub in (("all", np.ones(len(c), bool)), ("expiry days", exp), ("other days", ~exp), ("calls", ce), ("puts", ~ce)):
        rows.append(line(f"{nm} | {sub_nm}", base & sub))
        k = c[sub & ~base]
        rows[-1]["rest_of_subset"] = f"{len(k)} trades, {(k.ret_pct > 0).sum()}W, mean {k.ret_pct.mean():+.1f}"
print("\n" + pd.DataFrame(rows).to_string(index=False))

print("\ncalls and puts: how the VIX change sits (median vix_chg15): calls", round(v15[ce].median(), 3), " puts", round(v15[~ce].median(), 3),
      "; share with vix_chg15 < -0.05: calls", round(float((v15[ce] < -0.05).mean()), 2), " puts", round(float((v15[~ce] < -0.05).mean()), 2))

m = (v15 < -0.05).to_numpy()
x = c[m].copy()
x["hm"] = x.sod_in.apply(lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}")
print("\nthe 28 trades with vix_chg15 < -0.05:")
print(x[["day", "hm", "rr", "dte_in", "ret_pct", "reason", "w_vix_chg5", "w_vix_chg15", "w_vix_chg30", "w_vix_day_pos", "w_strad_state", "w_atm_iv_chg5", "w_opt_iv_chg5"]].round(2).to_string(index=False))
print("\nby day (blocked n, blocked sum | kept n, kept sum):")
for d, g in c.groupby("day"):
    b = g[m[g.index]]
    k = g[~m[g.index]]
    print(f"  {d}  blocked {len(b):2d} {b.ret_pct.sum():+7.1f} ({int((b.ret_pct > 0).sum())}W)   kept {len(k):2d} {k.ret_pct.sum():+7.1f} ({int((k.ret_pct > 0).sum())}W)")

# leave one day out: does the blocked set stay a losing set without any single day?
print("\nleave-one-day-out for vix_chg15 < -0.05 (blocked sum, winners/n without that day):")
for d in sorted(c.day.unique()):
    b = c[m & (c.day != d).to_numpy()]
    print(f"  without {d}: n {len(b)}, {int((b.ret_pct > 0).sum())}W, sum {b.ret_pct.sum():+.1f}")

S1 = pd.read_csv(__file__.replace("s08_vixfall.py", "crossfamily_stage1.csv"))
print("\nother families (s07 stage 1), the VIX-change conditions:")
print(S1[S1.item.isin(["vix_chg5", "vix_chg15", "vix_chg30"])][["cond", "oth_n_true", "oth_days", "oth_diff", "oth_days_worse", "oth_t"]].to_string(index=False))
