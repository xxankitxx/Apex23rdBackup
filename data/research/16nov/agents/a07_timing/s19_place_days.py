"""s19: per-day account change of the same book in each clock placement (from admit_scan.pkl), and the cluster
(spot / lvl / t28, 42 books) summarised per placement: median change with and without the single worst and best day."""
import sys, pickle
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
R = pickle.load(open(r"D:\ApexOptions\data\research\16nov\agents\a07_timing\admit_scan.pkl", "rb"))
bt = lab.books_table().set_index("book")
DAYS = lab.DISCOVERY
for b in ("spot_pb45", "t28_fill", "lvl_trail_rx_be"):
    rows = []
    for pl in ("h1", "mid", "aft", "any"):
        d = R[(b, pl)]["diff"]
        rows.append({"place": pl, **{x[5:]: round(d[x]) for x in DAYS}, "sum": round(sum(d.values()))})
    print(f"-- {b}"); print(pd.DataFrame(rows).to_string(index=False))

print("\n== the cluster (spot, lvl, t28 families): per placement, across books ==")
rows = []
for pl in ("h1", "mid", "aft", "any"):
    books = [b for (b, p) in R if p == pl and bt.family.get(b) in ("spot", "lvl", "t28")]
    M = np.array([[R[(b, pl)]["diff"][x] for x in DAYS] for b in books])
    tot = M.sum(1)
    exw = tot - M.min(1); exb = tot - M.max(1)
    better = (M > 1e-9).sum(1); worse = (M < -1e-9).sum(1)
    rows.append({"place": pl, "books": len(books), "raise": int((tot > 0).sum()), "median_sum": round(float(np.median(tot)), 1),
                 "median_without_worst_day": round(float(np.median(exw)), 1), "median_without_best_day": round(float(np.median(exb)), 1),
                 "median_days_better": float(np.median(better)), "median_days_worse": float(np.median(worse)),
                 "books_better>worse": int((better > worse).sum())})
    day_med = np.median(M, axis=0)
    rows[-1].update({x[5:]: round(float(v)) for x, v in zip(DAYS, day_med)})
print(pd.DataFrame(rows).to_string(index=False))
print("(the day columns are the median change across the cluster's books on that day)")
