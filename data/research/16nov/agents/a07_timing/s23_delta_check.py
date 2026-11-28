"""s23: the owner's fixed rule |delta| >= 0.52. The entry delta of the trades the account would copy from t28_fill and
spot_pb45 between 10:15 and 13:30, and their premium, hold time and exit reasons."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd, numpy as np
pd.set_option("display.width", 220)
df = lab.trades()
for b in ("t28_fill", "spot_pb45", "c20_9y"):
    g = df[(df.book == b) & (df.w_mins_open >= 60) & (df.w_mins_open < 255)]
    d = g.delta_in.abs()
    print(f"{b}: {len(g)} own trades 10:15-13:30; |delta| min {d.min():.3f}, 5 % {d.quantile(0.05):.3f}, median {d.median():.3f}; below 0.52: {int((d < 0.52).sum())}; missing {int(d.isna().sum())}; "
          f"premium median {g.entry.median():.0f}; hold median {g.hold_s.median() / 60:.1f} min, max {g.hold_s.max() / 60:.0f} min")
    print("    why bought:", g.why.astype(str).str.slice(0, 22).value_counts().head(6).to_dict())
    print("    why sold:  ", g.reason.astype(str).str.slice(0, 22).value_counts().head(6).to_dict())
