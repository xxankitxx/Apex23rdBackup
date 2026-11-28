import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd, arena
P = pd.read_csv(r"D:\ApexOptions\data\research\14nov\agents\expiry\final_pooled_fresh.csv")
for name, g in P.groupby("idea"):
    arena.record("expiry", name + "@final_pooled_fresh", g, "pooled with the champion re-priced in memory on every expiry day (the shared cache lacks 4 found and all judged expiry days)")
arena.record("expiry", "deep_index_checks", pd.DataFrame([dict(cells=46, note="deep.py: follow/fade z10..60 x thr 0.3/0.45/0.6, expiry vs normal, by time of day and year; deep2.py: OR first-close fade x 4 buffers x expiry/normal, momentum by rv tercile; 1-minute futures, 482 sessions 30 Nov 2022 - 13 Nov 2024 (102 expiry), index points only, no holdout data")]),
             "index-level event studies on the pre-holdout four-year set (not arena-priced)")
print(sum(1 for _ in open(r"D:\ApexOptions\data\research\14nov\agents\expiry\trials.jsonl", encoding="utf-8")))
