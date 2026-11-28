"""calculus 10: where an option buyer's money goes. For each arena trade: the delta part 100 * delta * dF / premium
(delta from Black-76 at entry on the model IV) against the realised result; the gap is spread + theta + vega
(real-IV changes) + gamma. By days to expiry and time of day."""
import sys, os, glob
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
from apex import fastlab as FL
C = arena.champion_trades(); found = set(arena.sessions("found"))
Ts = {"champion": C[C.day.isin(found)],
      "ignite": pd.read_parquet("trades/s01__ignite_v2_a1_def.parquet"),
      "ke15fade": pd.read_parquet("trades/s01__ke15_fade_fx.parquet"),
      "d1v40": pd.read_parquet("trades/s09__d1_v40_2_def.parquet"),
      "ctl_v40": pd.read_parquet("trades/s09__ctl_d2plus_v40_2_def.parquet")}
allT = pd.concat([T.assign(src=k) for k, T in Ts.items()], ignore_index=True)
rows = []
for d, g in allT.groupby("day"):
    D = lab1s.session(d, fwd=FL.load_day(d)["fwd"].copy()) if d in arena.REC else lab1s.session(d)
    if D is None: continue
    fw = FL._ffill0(D["fwd"])
    for r in g.itertuples():
        F0, F1 = fw[r.i_in], fw[min(r.i_out, len(fw) - 1)]
        dl, gm, th = FL.greeks(F0, float(r.K), D["T"][r.i_in], D["iv"], r.side == "CE")
        sg = 1 if r.side == "CE" else -1
        dret = 100 * float(dl) * (F1 - F0) / r.e
        gret = 100 * 0.5 * float(gm) * (F1 - F0) ** 2 / r.e
        rows.append(dict(src=r.src, day=d, dte=r.dte, minute=r.minute, ret=r.ret, dret=dret, gret=gret, hold=r.hold_s, prem=r.e, mv=sg * (F1 - F0)))
R = pd.DataFrame(rows)
R["gap"] = R.ret - R.dret - R.gret
R.to_parquet("costs.parquet")
pd.set_option("display.width", 200)
print(R.groupby("src")[["ret", "dret", "gret", "gap", "hold", "prem"]].mean().round(2))
R["dteb"] = R.dte.clip(upper=3)
print(R.groupby(["dteb"])[["ret", "dret", "gret", "gap", "hold", "prem"]].agg("mean").round(2), R.groupby("dteb").size())
R["tb"] = pd.cut(R.minute, [0, 45, 105, 195, 255, 400], right=False)
print(R[R.dte > 0].groupby("tb", observed=True)[["ret", "dret", "gret", "gap", "hold"]].mean().round(2))
R["gap_per_hr"] = R.gap / (R.hold / 3600)
print("gap per hour of hold, by dte:", R.groupby("dteb").gap_per_hr.median().round(2).to_dict())
