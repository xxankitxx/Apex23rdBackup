import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
from apex import fastlab as FL
T = pd.read_parquet(os.path.join(HERE, "p4_trades.parquet"))
info = pd.read_csv(os.path.join(HERE, "cache_found_info.csv")); Z = np.load(os.path.join(HERE, "cache_found.npz"))
fw = {d: FL._ffill0(Z["fwd"][k]) for k, d in enumerate(info.day)}
fsd = {d: Z["fs"][k] for k, d in enumerate(info.day)}
em = dict(zip(info.day, info.em))
for v in ["E_exh_tpNone_sl0.99_hold120", "E_exh_centre", "E_hurdle_CE_h120", "E_hurdle_PE_h120", "N_acc300z2.0f0.4_t180", "N_hurdle_CE_h180", "N_hurdle_PE_h180"]:
    g = T[T.variant == v].copy()
    sg = np.where(g.side == "CE", 1, -1)
    g["mv"] = [s * (fw[d][min(o, 22500)] - fw[d][i]) for s, d, i, o in zip(sg, g.day, g.i_in, g.i_out)]
    g["mvs"] = [s * (fsd[d][min(o, 22500)] - fsd[d][i]) for s, d, i, o in zip(sg, g.day, g.i_in, g.i_out)]
    for h in (30, 60, 120, 180):
        g[f"f{h}"] = [s * (fsd[d][min(i + h, 22500)] - fsd[d][i]) for s, d, i in zip(sg, g.day, g.i_in)]
    g["sig"] = [s * (fsd[d][i - 1] - fw[d][i]) for s, d, i in zip(sg, g.day, g.i_in)]   # entry fwd vs smoothed at signal
    print(f"{v:30} n {len(g)} ret {g.ret.mean():+.2f}  fwd move over trade {g.mv.mean():+.2f}pt  fs-move {g.mvs.mean():+.2f}  "
          f"fs fwd 30/60/120/180: {g.f30.mean():+.2f} {g.f60.mean():+.2f} {g.f120.mean():+.2f} {g.f180.mean():+.2f}  prem {g.e.mean():.0f}  (fs_sig - fwd_entry) {g.sig.mean():+.2f}")
