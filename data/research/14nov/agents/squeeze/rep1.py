"""account-level replays (found only) of the pre-stated squeeze-fade hypotheses; every variant recorded."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\squeeze")
import numpy as np, pandas as pd
import sim
A = pd.read_parquet("events_found.parquet"); F = pd.read_parquet("events_fade_found.parquet")
E = pd.concat([A, F], ignore_index=True)
E["xday"] = np.where(E.bside == "CE", E.dayhi, E.daylo)
nrm = ~E.exp
V = {
  # the classic squeeze (buy the break of a compressed box) -- the theme's own hypothesis, for the record
  "brk_z07_all_N":      (nrm & (E.kind == "brk") & (E.zr <= 0.7), "N"),
  "brk_z07_all_S":      (nrm & (E.kind == "brk") & (E.zr <= 0.7), "S"),
  "ext_W1200up_N":      (nrm & (E.kind == "ext") & (E.W >= 1200), "N"),
  # squeeze-fade: the break of a compressed box to a new day extreme is a false break
  "fbrk_xday_Q":        (nrm & (E.kind == "fbrk") & E.xday, "Q"),
  "fbrk_xday_W":        (nrm & (E.kind == "fbrk") & E.xday, "W"),
  "fext_xday_Q":        (nrm & (E.kind == "fext") & E.xday, "Q"),
  "fext_xday_W":        (nrm & (E.kind == "fext") & E.xday, "W"),
  "fbrk_z07_Q":         (nrm & (E.kind == "fbrk") & (E.zr <= 0.7), "Q"),
  "fbrk_z07_W":         (nrm & (E.kind == "fbrk") & (E.zr <= 0.7), "W"),
  "fext_z07_W":         (nrm & (E.kind == "fext") & (E.zr <= 0.7), "W"),
}
out = []
for k, (m, ex) in V.items():
    R, T = sim.score(E, m, ex, k, note=f"table replay found normal, exit {ex}")
    out.append(R)
R = pd.concat(out, ignore_index=True); sim.show(R)
