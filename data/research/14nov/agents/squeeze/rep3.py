"""more-trades relaxations of the day-extreme fade and the pure tight-box false-break fade (found, normal, exit Q)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\squeeze")
import numpy as np, pandas as pd
import sim
F = pd.read_parquet("events_fade_found.parquet")
F["xday"] = np.where(F.bside == "CE", F.dayhi, F.daylo)
F["bpos"] = np.where(F.bside == "CE", F.daypos, -F.daypos)     # where the break sits in the day's range so far (+0.5 = at the extreme)
nb = (~F.exp) & (F.kind == "fbrk")
V = {"fbrk_z05_Q": nb & (F.zr <= 0.5),
     "fbrk_xday_or_z05_Q": nb & (F.xday | (F.zr <= 0.5)),
     "fbrk_top10_Q": nb & (F.bpos >= 0.4)}
out = []
for k, m in V.items():
    R, T = sim.score(F, m, "Q", k, note="found normal, exit Q"); out.append(R)
sim.show(pd.concat(out, ignore_index=True))
