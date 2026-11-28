"""s08: what is in the per-second futures history (data/research/hist1s, broker seconds, 14 Nov 2024 on)? ONE file is
opened, from 2025, far before the discovery and sealed sessions. Read-only."""
import glob
import os
import pandas as pd

pd.set_option("display.width", 200)
H = r"D:\ApexOptions\data\research\hist1s"
fs = sorted(glob.glob(os.path.join(H, "fut_*.parquet")))
days = [os.path.basename(f)[:-8].split("_")[-1] for f in fs]
print(len(fs), "files; first", days[0], "last", days[-1])
print("sessions before 2026-10-19:", sum(d < "2026-10-19" for d in days), " from 2026-10-19 on (NOT to be loaded):", sum(d >= "2026-10-19" for d in days))
f = [x for x, d in zip(fs, days) if d == "2025-06-10"] or [fs[100]]
df = pd.read_parquet(f[0])
print(f[0]); print(df.dtypes); print(len(df)); print(df.head(8).to_string()); print(df.tail(3).to_string())
print(df.describe().round(2).to_string())
