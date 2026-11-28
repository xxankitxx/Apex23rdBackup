"""s01: what do the charter books do, per day. Own-book results (no account)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)

BOOKS = ["fade20", "fade60", "fade60x", "fade3x", "orbfade", "thr_sis", "thr_hw", "fade_switch", "fade_switch_r002",
         "straddle_spike", "premium_momentum"]
df = lab.trades()
print("all rows", len(df), "books", df.book.nunique())
d = df[df.book.isin(BOOKS)].copy()
print("rows for charter books", len(d))

# trades per book per day, sum ret
days = lab.DISCOVERY
rows = []
for b in BOOKS:
    g = d[d.book == b]
    r = {"book": b, "family": g.family.iloc[0] if len(g) else "", "n": len(g), "days": g.day.nunique(),
         "win": int((g.ret_pct > 0).sum()), "sum_ret": round(g.ret_pct.sum(), 1), "mean": round(g.ret_pct.mean(), 2) if len(g) else None}
    for x in days:
        gg = g[g.day == x]
        r[x[5:]] = f"{len(gg)}:{gg.ret_pct.sum():+.0f}" if len(gg) else "."
    rows.append(r)
print(pd.DataFrame(rows).to_string(index=False))

# the own-book day results (compounded) from books_by_day
B = lab.books_by_day()
print()
print("keys of a book record:", list(B[days[0]]["orbfade"].keys()) if "orbfade" in B[days[0]] else "no orbfade")
t0 = None
for x in days:
    for b in BOOKS:
        tr = (B[x].get(b) or {}).get("trades") or []
        if tr and t0 is None:
            t0 = tr[0]
print("trade dict keys:", [k for k in t0.keys() if k != "weather_trig"])
print("n photograph items", len(t0.get("weather_trig") or {}))

# every trade of the rare books
cols = ["day", "book", "time_in", "time_out", "rr", "strike", "entry", "exit", "ret_pct", "reason", "why", "delta_in", "hold_s", "peak_pts", "worst_pts", "dte_in"]
for b in ["fade20", "fade60", "fade60x", "fade3x", "orbfade", "thr_sis", "thr_hw", "straddle_spike"]:
    g = d[d.book == b].sort_values(["day", "sod_in"])
    print("\n=====", b, len(g))
    print(g[cols].to_string(index=False))
