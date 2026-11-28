"""where does a scalp's money go? option return vs the delta-implied return of the future's move over the hold."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
from apex import fastlab as FL
T = pd.read_parquet(os.path.join(HERE, "p3_trades.parquet"))
info = pd.read_csv(os.path.join(HERE, "cache_found_info.csv")); Z = np.load(os.path.join(HERE, "cache_found.npz"))
fwd = {d: Z["fwd"][k] for k, d in enumerate(info.day)}
iv = dict(zip(info.day, info.iv)); T0 = dict(zip(info.day, info.T0)); dte0 = dict(zip(info.day, info.dte0))
def deco(T):
    F0 = np.array([FL._ffill0(fwd[d])[i] for d, i in zip(T.day, T.i_in)])
    F1 = np.array([FL._ffill0(fwd[d])[min(i, 22500)] for d, i in zip(T.day, T.i_out)])
    sg = np.where(T.side == "CE", 1, -1)
    Tm = np.array([max(T0[d] - i / FL.YEAR_S, 60 / FL.YEAR_S) for d, i in zip(T.day, T.i_in)])
    dl, gm, _ = FL.greeks(F0, T.K.to_numpy().astype(float), Tm, np.array([iv[d] for d in T.day]), T.side.to_numpy() == "CE")
    mv = sg * (F1 - F0)
    model = 100 * (np.abs(dl) * mv + 0.5 * gm * mv ** 2) / T.e.to_numpy()
    return mv, model
for v in ["exh180z1.5|tp10_sl6_h300", "mv300z2.0|tp15_sl10_h180", "dev120z2.0|tp15_sl10_h300", "mv120z2.5|tp10_sl10_h300", "exh180z1.5|tp6_sl10_h600"]:
    S = T[T.variant == v].copy()
    mv, model = deco(S)
    S["mv"] = mv; S["model"] = model; S["resid"] = S.ret - S.model; S["exp"] = S.day.map(dte0)
    for ex, g in S.groupby("exp"):
        print(f"{v:28} exp={ex!s:5} n {len(g):4}  ret {g.ret.mean():+.2f}  delta+gamma model {g.model.mean():+.2f}  resid {g.resid.mean():+.2f}  mv {g.mv.mean():+.2f}pt  hold {g.hold_s.mean():.0f}s  prem {g.e.mean():.0f}  why {g.why.value_counts().to_dict()}")
