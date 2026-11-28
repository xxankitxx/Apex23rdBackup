"""s01: the charter's books, their record by day. Book-level numbers are the sum of each trade's own ret_pct (not an
all-in account), plus mean per trade, win rate and the number of days above zero."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
df = lab.trades()
FAM = ["gen2_n", "gen2_p", "gen2_s", "v1_grid", "apex", "control"]
d = df[df.family.isin(FAM)].copy()
print("rows", len(d), "books", d.book.nunique())
print(d.groupby("family").book.nunique())
days = sorted(df.day.unique())
print("days", days)
print("columns (non-w):", [c for c in df.columns if not c.startswith("w_")])

rows = []
for (fam, book), g in d.groupby(["family", "book"]):
    byd = g.groupby("day").ret_pct.sum()
    nd = g.groupby("day").size()
    r = {"family": fam, "book": book, "n": len(g), "days": g.day.nunique(), "sum": g.ret_pct.sum(), "mean": g.ret_pct.mean(),
         "win": (g.ret_pct > 0).mean(), "days_up": int((byd > 0).sum()), "days_dn": int((byd < 0).sum()),
         "best_day": byd.max(), "sum_wo_best": g.ret_pct.sum() - byd.max(), "med_hold": g.hold_s.median()}
    for x in days:
        r[x[5:]] = round(byd.get(x, np.nan), 0)
    rows.append(r)
t = pd.DataFrame(rows).sort_values(["family", "sum"], ascending=[True, False])
print(t.round(2).to_string(index=False))
t.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a14_gen2\o_overview.csv", index=False)

# trades per day
print("\ntrades per day")
print(d.pivot_table(index="book", columns="day", values="ret_pct", aggfunc="size").fillna(0).astype(int).to_string())
# reason and why distribution of a few
for b in ["n02_ctl_mr", "s03_recruit", "n06_ctl_breadth", "random_entry", "futures_only", "apex_edge", "p02_clock"]:
    g = d[d.book == b]
    print("\n", b, "reasons:", g.reason.astype(str).str.slice(0, 18).value_counts().head(8).to_dict())
    print("   why sample:", g.why.astype(str).head(2).tolist())
    print("   ep_type:", g.ep_type.value_counts().head(5).to_dict(), " delta_in mean", round(g.delta_in.abs().mean(), 3),
          " fill_delay", round(g.fill_delay_s.mean(), 2), "entry mean", round(g.entry.mean(), 1))
