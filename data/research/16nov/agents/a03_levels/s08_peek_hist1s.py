"""s08: what the per-second year files of 14 Nov hold (schema + a few rows), reading ONLY days before 19 Oct 2026."""
import os
import pandas as pd
import pyarrow.parquet as pq

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
H = r"D:\ApexOptions\data\research\hist1s"
CUT = "2026-10-19"
for nm in ("expiry_class.parquet", "classes_run.parquet", "champion_1s.parquet", "expiry_real.parquet"):
    p = os.path.join(H, nm)
    sch = pq.read_schema(p)
    print("\n", nm, [f"{f.name}:{f.type}" for f in sch])
    if "day" in sch.names:
        t = pd.read_parquet(p, filters=[("day", "<", CUT)])
        print(" rows before the window:", len(t), "days", t.day.nunique(), t.day.min(), t.day.max())
        print(t.head(4).to_string())
        for c in ("book", "cls", "src", "variant", "name", "mode"):
            if c in t.columns:
                print(" ", c, t[c].value_counts().to_dict())
names = sorted(os.listdir(H))
f = [n for n in names if n.startswith("fut_")]
print("\nfut files:", len(f), f[:2], f[-2:])
p = os.path.join(H, f[0])
print([f"{x.name}:{x.type}" for x in pq.read_schema(p)])
print(pd.read_parquet(p).head(3).to_string())
