"""s01: each t28 / lvl / edge book's own record by day (own paper account, all-in, compounded within the day)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
df = lab.trades()
fam = df[df.family.isin(["t28", "lvl", "edge"])].copy()
print("rows", len(fam), "books", fam.book.nunique())
print(sorted(fam.book.unique()))
print("columns non-w:", [c for c in df.columns if not c.startswith("w_")])


def day_ret(g):
    c = 1.0
    for r in g.sort_values("t_in").ret_pct:
        c *= 1 + r / 100.0
    return 100 * (c - 1)


days = lab.DISCOVERY
rows = []
for b, g in fam.groupby("book"):
    r = {"book": b, "fam": g.family.iloc[0], "n": len(g), "win": round(g.win.mean(), 2), "mean": round(g.ret_pct.mean(), 2)}
    tot = 0
    dr = []
    for d in days:
        gd = g[g.day == d]
        v = day_ret(gd) if len(gd) else 0.0
        dr.append(v)
        r[d[5:]] = round(v, 0)
    r["sum"] = round(sum(dr), 1)
    r["sum_xbest"] = round(sum(dr) - max(dr), 1)
    r["up"] = sum(v > 0 for v in dr)
    r["dn"] = sum(v < 0 for v in dr)
    r["last5"] = round(sum(dr[-5:]), 1)
    r["exp"] = round(sum(v for d, v in zip(days, dr) if d in lab.EXPIRY), 1)
    r["norm"] = round(sum(v for d, v in zip(days, dr) if d not in lab.EXPIRY), 1)
    rows.append(r)
out = pd.DataFrame(rows).sort_values(["fam", "sum"], ascending=[True, False])
print(out.to_string(index=False))
out.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s01_by_day.csv", index=False)

# the live account and c20_9y for reference, same compounding
for b in ["conductor", "c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"]:
    g = df[df.book == b]
    dr = [day_ret(g[g.day == d]) if len(g[g.day == d]) else 0.0 for d in days]
    print(b, "n", len(g), "sum", round(sum(dr), 1), "xbest", round(sum(dr) - max(dr), 1), "up", sum(v > 0 for v in dr), "last5", round(sum(dr[-5:]), 1),
          " ".join(f"{d[5:]} {v:+.0f}" for d, v in zip(days, dr)))

# trade counts per day per book
print(fam.pivot_table(index="book", columns="day", values="ret_pct", aggfunc="size", fill_value=0).to_string())
# 'why' kinds
print(fam.groupby(["family", fam.why.str.slice(0, 22)]).agg(n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean")).round(2).to_string())
