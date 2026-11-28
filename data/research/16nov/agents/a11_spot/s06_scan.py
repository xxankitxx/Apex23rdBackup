"""s06: every spot book x 22 coarse scenario conditions, admitted BEHIND the live pool. 16 x 22 = 352 account runs.
usage: s06_scan.py <first book index> <last book index (exclusive)>   -> s06_scan_<i>_<j>.csv / .out"""
import sys, json, time
from harness import *
import pandas as pd
i0, i1 = int(sys.argv[1]), int(sys.argv[2])
rows = []
t0 = time.time()
out = open(f"s06_scan_{i0}_{i1}.out", "w")
for b in SPOT[i0:i1]:
    out.write(f"\n##### {b}\n")
    for cn, f in CONDS.items():
        row, _ = run([b], {b: f}, n_perm=2000)
        out.write(fmt(cn, row) + "\n"); out.flush()
        rows.append(dict(book=b, cond=cn, **{k: v for k, v in row.items() if k not in ("by_day", "by_day_diff")},
                         by_day_diff=json.dumps(row["by_day_diff"])))
pd.DataFrame(rows).to_csv(f"s06_scan_{i0}_{i1}.csv", index=False)
print("runs:", len(rows), "clearing the bar:", sum(1 for r in rows if r["add_n"] >= 10 and r["add_days"] >= 5 and r["dSum"] > 0 and r["better"] >= r["worse"] and r["dSum_noBestDiff"] > 0), "seconds", round(time.time() - t0))
