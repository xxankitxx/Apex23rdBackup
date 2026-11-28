"""scalp p5 (FOUND only): plateau of the normal-day acceleration burst; stopping-rule CONTROLS (random entries with
the same TP / SL shape) for the expiry exhaustion fade and the normal-day ladder; the fade with 30 / 60 s time exits."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import simlib2 as S, fams, slib, arena
from p4_grid_lib import X_, only, rnd, accel
V = {}
T180 = X_(dict(sl=0.99, tp=None, hold=180))
for z in (1.5, 2.0, 2.5):
    for fr in (0.3, 0.4, 0.5):
        if (z, fr) == (2.0, 0.4):
            continue
        V[f"N_acc300z{z}f{fr}_t180"] = only("normal", (lambda z, fr: lambda c, k: fams.with_exits(accel(c, k, z=z, frac=fr), T180))(z, fr))
for h in (120, 300):
    V[f"N_acc300z2.0f0.4_t{h}"] = only("normal", (lambda h: lambda c, k: fams.with_exits(accel(c, k), X_(dict(sl=0.99, tp=None, hold=h))))(h))
V["N_union_acc_mv120z3_t180"] = only("normal", lambda c, k: fams.with_exits(sorted(accel(c, k) + fams.mom(c, k, 120, 3.0)), T180))
for side in ("CE", "PE"):
    V[f"N_ctrl_{side}_tp15sl10h180"] = only("normal", lambda c, k, side=side: [(i, side, "rnd", X_(dict(sl=0.10, tp=0.15, hold=180))) for i in range(600, 20400, 900)])
    for tp, sl in ((0.04, 0.15), (0.06, 0.10)):
        V[f"E_ctrl_{side}_tp{tp}sl{sl}h300"] = only("expiry", (lambda side, tp, sl: lambda c, k: [(i, side, "rnd", X_(dict(sl=sl, tp=tp, hold=300))) for i in range(600, 19200, 300)])(side, tp, sl))
for h in (30, 60):
    V[f"E_exh_time{h}"] = only("expiry", (lambda h: lambda c, k: fams.with_exits(fams.exh(c, k, 1.5), X_(dict(sl=0.99, tp=None, hold=h))))(h))
print(len(V), "variants", flush=True)
TT = S.run_many(V, "found", logf=os.path.join(HERE, "p5.log"))
rows = []
for v, T in TT.items():
    typ = ("expiry",) if v.startswith("E_") else ("normal",)
    R = S.score(v, T, "found", day_types=typ)
    arena.record("scalp", v, R, "p5 found only")
    rows.append(R)
pd.concat(rows, ignore_index=True).to_csv(os.path.join(HERE, "p5_grid.csv"), index=False)
pd.concat([T.assign(variant=v) for v, T in TT.items() if len(T)], ignore_index=True).to_parquet(os.path.join(HERE, "p5_trades.parquet"))
print("done", flush=True)
