"""s24: why does the replica on the broker's per-second history meet so few of the engine's entries on 6 Nov (s12)?
Are the two clocks aligned? 6 Nov is a DISCOVERY session held by both sources. Correlation of 5-second changes of the
engine's futures mid (fastlab cache) with the broker's last price shifted by -10..+10 s, and the size of the
difference between the two series."""
import glob
import os
import numpy as np
import pandas as pd

day = "2026-11-06"
H = r"D:\ApexOptions\data\research\hist1s"
f = [x for x in glob.glob(os.path.join(H, "fut_*.parquet")) if os.path.basename(x)[:-8].split("_")[-1] == day][0]
df = pd.read_parquet(f)
sod = df["datetime"].str.slice(11, 13).astype(int) * 3600 + df["datetime"].str.slice(14, 16).astype(int) * 60 + df["datetime"].str.slice(17, 19).astype(int)
n = 6 * 3600 + 5 * 60
b = np.full(n, np.nan)
i = (sod - (9 * 3600 + 15 * 60)).to_numpy()
ok = (i >= 0) & (i < n)
b[i[ok]] = df["close"].to_numpy(float)[ok]
b = pd.Series(b).ffill().to_numpy()
with np.load(os.path.join(r"D:\ApexOptions\data\research\fastlab", day + ".npz"), allow_pickle=False) as z:
    e = pd.Series(z["fmid"].astype(float)[:n]).ffill().to_numpy()
print("file", os.path.basename(f), " broker rows", len(df), " broker seconds with a print", int(ok.sum()), "of", n)
print("level difference broker - engine: median", round(float(np.nanmedian(b - e)), 2), " 5 % / 95 %", np.round(np.nanpercentile(b - e, [5, 95]), 2))
k = 5
de = e[k:] - e[:-k]
for lag in range(-10, 11):
    bs = np.roll(b, lag)
    db = bs[k:] - bs[:-k]
    m = np.isfinite(de) & np.isfinite(db)
    m[:600] = False; m[-600:] = False
    print(f"broker shifted {lag:+3d} s: corr of 5-s changes {np.corrcoef(de[m], db[m])[0, 1]:.3f}", end="   ")
    if (lag + 10) % 3 == 2:
        print()
print()
