"""s05: what is in the broker 1-second history caches of 14 Nov (schema and counts), reading ONLY days before the
recorded window (day < 2026-10-19), so that no sealed session (22, 23, 28, 30 Oct, 2, 5 Nov) is ever loaded."""
import os
import pyarrow.parquet as pq
import pandas as pd

pd.set_option("display.width", 250)
H = r"D:\ApexOptions\data\research\hist1s"
for f in ("champion_1s.parquet", "classes_run.parquet"):
    p = os.path.join(H, f)
    sch = pq.read_schema(p)
    print(f, os.path.getsize(p), "bytes")
    print("  columns:", [(n, str(t)) for n, t in zip(sch.names, sch.types)])
    t = pd.read_parquet(p, filters=[("day", "<", "2026-10-19")])
    print("  rows before the window:", len(t), "days", t.day.nunique(), t.day.min(), t.day.max())
    for c in ("book", "src", "side", "why", "tag", "dte"):
        if c in t.columns:
            print("  ", c, t[c].value_counts().head(12).to_dict())
    print(t.head(5).to_string())
    if "book" in t.columns:
        print(t.groupby("book").ret.agg(["size", "mean", lambda x: (x > 0).mean()]).round(2))
