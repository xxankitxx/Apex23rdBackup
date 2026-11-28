"""exit plateau for the day-extreme fade (found only); every exit variant recorded."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\squeeze")
import numpy as np, pandas as pd
import sim, build3
G = pd.read_parquet("events_xgrid_found.parquet")
out = []
for kind in ("fbrk", "fext", "both"):
    k = (G.kind.isin(["fbrk", "fext"]) if kind == "both" else (G.kind == kind))
    for ex in build3.GN:
        R, T = sim.score(G, (~G.exp) & k, ex, f"x{kind}_{ex}", note=f"day-extreme fade exit grid, found normal")
        out.append(R)
    for ex in build3.GE:
        R, T = sim.score(G, G.exp & k, ex, f"x{kind}_{ex}", typs=("expiry",), note=f"day-extreme fade exit grid, found expiry")
        out.append(R)
R = pd.concat(out, ignore_index=True); sim.show(R)
