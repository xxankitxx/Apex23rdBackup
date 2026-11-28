"""s06: (a) the same 411-condition scan on the expiry-day trades alone and on the other days alone (a buyer's vega and
gamma are very different on a 0-DTE day); (b) dose-response: c20_9y's results by quintile of the main items."""
import numpy as np
import pandas as pd
from common import book, NUMERIC
from scanlib import scan

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 60)
c = book("c20_9y")
for name, sub in (("EXPIRY days (dte 0)", c[c.dte_in == 0]), ("NON-expiry days (dte > 0)", c[c.dte_in > 0])):
    sub = sub.reset_index(drop=True)
    T, o = scan(sub, n_perm=3000, min_n=8, min_days=4 if "NON" in name else 3)
    print(f"\n=== {name}: {len(sub)} trades on {sub.day.nunique()} days, win {int((sub.ret_pct > 0).sum())}, mean {sub.ret_pct.mean():+.2f}")
    print(o)
    print(T[T.size_ok].sort_values("z").head(14)[["cond", "n", "days", "win", "lose", "sum", "mean", "kept_sum", "z", "p_shuffle", "p_family", "shape_ok"]].to_string(index=False))
    T.to_csv(__file__.replace("s06_split.py", f"scan_{'expiry' if 'EXP' in name and 'NON' not in name else 'nonexpiry'}.csv"), index=False)

print("\n\n=== dose-response on c20_9y (all 88): quintiles of each item: n, winners, mean ret, and the same after removing each day's mean")
c["dm"] = c.ret_pct - c.groupby("day").ret_pct.transform("mean")
rows = []
for it in NUMERIC:
    s = c["w_" + it].astype(float)
    if s.notna().sum() < 40:
        continue
    try:
        q = pd.qcut(s, 5, labels=False, duplicates="drop")
    except ValueError:
        continue
    g = c.groupby(q)
    n = g.ret_pct.count().astype(int).tolist()
    w = g.ret_pct.apply(lambda x: int((x > 0).sum())).tolist()
    m = g.ret_pct.mean().round(1).tolist()
    dm = g.dm.mean().round(1).tolist()
    rho = pd.Series(s).corr(c.ret_pct, method="spearman")
    rho_dm = pd.Series(s - s.groupby(c.day).transform("mean")).corr(c.dm, method="spearman")
    rows.append(dict(item=it, n=sum(n), win_by_q=" ".join(f"{a}/{b}" for a, b in zip(w, n)), mean_by_q=" ".join(f"{x:+.0f}" for x in m),
                     within_day_by_q=" ".join(f"{x:+.0f}" for x in dm), rho=round(rho, 2), rho_within_day=round(rho_dm, 2)))
D = pd.DataFrame(rows)
print(D.to_string(index=False))
D.to_csv(__file__.replace("s06_split.py", "dose_response.csv"), index=False)
print("\n|rho_within_day| >= 0.21 is the 5 % two-sided level for n = 88 on ONE test;", len(D), "items here")
