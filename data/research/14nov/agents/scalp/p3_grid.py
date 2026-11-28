"""scalp p3 (FOUND only): entry families x a scalp exit grid, real-IV option prices through the harness."""
import sys, os, json, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import simlib, fams, arena
FAM = {
    "mv180z2.5": lambda c, k: fams.mom(c, k, 180, 2.5),
    "mv120z2.5": lambda c, k: fams.mom(c, k, 120, 2.5),
    "mv300z2.0": lambda c, k: fams.mom(c, k, 300, 2.0),
    "mv60z3.0": lambda c, k: fams.mom(c, k, 60, 3.0),
    "dev120z2.0": lambda c, k: fams.dev(c, k, 120, 2.0),
    "exh180z2.0": lambda c, k: fams.exh(c, k, 2.0),
    "exh180z1.5": lambda c, k: fams.exh(c, k, 1.5),
    "fade20": lambda c, k: fams.fade4y(c, k, 20, 0.6),
}
EXITS = {"champ": None}
for tp, sl, hold in itertools.product((0.06, 0.10, 0.15), (0.06, 0.10), (180, 300, 600)):
    EXITS[f"tp{int(tp*100)}_sl{int(sl*100)}_h{hold}"] = dict(tp=tp, sl=sl, hold=hold, floor=None, trail=9999.0, ptrail=False, cool=30)
V = {}
for fn, ff in FAM.items():
    for en, ex in EXITS.items():
        V[f"{fn}|{en}"] = (lambda ff, ex: (lambda c, k: fams.with_exits(ff(c, k), ex)))(ff, ex)
print(len(V), "variants")
TT = simlib.run_many(V, "found")
rows = []
for v, T in TT.items():
    R = simlib.score(v, T, "found")
    arena.record("scalp", v, R, "p3 grid, found only")
    rows.append(R)
    if len(T):
        T.assign(variant=v).to_parquet(os.path.join(HERE, "trades", v.replace("|", "__") + ".parquet")) if False else None
A = pd.concat(rows, ignore_index=True)
A.to_csv(os.path.join(HERE, "p3_grid.csv"), index=False)
pd.concat([T.assign(variant=v) for v, T in TT.items() if len(T)], ignore_index=True).to_parquet(os.path.join(HERE, "p3_trades.parquet"))
print("done")
