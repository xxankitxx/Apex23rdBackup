"""scalp p4 (FOUND only): (a) the cost hurdle (fixed-time entries, no edge), (b) normal-day momentum bursts at higher
z with short time stops, (c) a one-axis-at-a-time robustness grid around the expiry-day exhaustion fade."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import simlib2 as S, fams, slib, arena


def X_(e):
    d = dict(floor=None, trail=9999.0, ptrail=False, cool=30); d.update(e); return d


def only(typ, f):
    return lambda c, k: (f(c, k) if (c["D"]["dte0"] == (typ == "expiry")) else [])


def rnd(side, hold, step=900):
    return lambda c, k: [(i, side, "rnd", X_(dict(sl=0.99, tp=None, hold=hold))) for i in range(600, 20400, step)]


def accel(c, k, L=300, z=2.0, frac=0.4, gap=180):
    X = fams.F(c, k)
    with np.errstate(invalid="ignore"):
        up = (X[f"z{L}"] >= z) & (X["m60"] >= frac * X[f"m{L}"]); dn = (X[f"z{L}"] <= -z) & (X["m60"] <= frac * X[f"m{L}"])
    return [(i, "CE" if sg > 0 else "PE", "acc") for i, sg in slib.edges(up, dn, gap) if i >= 300]


V = {}
TIME180 = X_(dict(sl=0.99, tp=None, hold=180))
TPSL = X_(dict(sl=0.10, tp=0.15, hold=180))
for hold in (180, 300, 600):
    for side in ("CE", "PE"):
        V[f"N_hurdle_{side}_h{hold}"] = only("normal", rnd(side, hold))
for L, z in ((120, 3.0), (120, 3.5), (180, 3.0), (300, 2.5), (300, 3.0)):
    for en, ex in (("t180", TIME180), ("tp15sl10h180", TPSL)):
        V[f"N_mv{L}z{z}_{en}"] = only("normal", (lambda L, z, ex: lambda c, k: fams.with_exits(fams.mom(c, k, L, z), ex))(L, z, ex))
for en, ex in (("t180", TIME180), ("tp15sl10h180", TPSL)):
    V[f"N_acc300z2.0f0.4_{en}"] = only("normal", (lambda ex: lambda c, k: fams.with_exits(accel(c, k), ex))(ex))
# expiry: exhaustion fade, centre z1.5 L180 back30, tp 6 % sl 10 % hold 300 cool 30
C = dict(z=1.5, L=180, back=30, tp=0.06, sl=0.10, hold=300, cool=30)
grid = [dict()] + [dict(z=v) for v in (1.25, 1.75, 2.0)] + [dict(L=v) for v in (120, 300)] + [dict(back=v) for v in (15, 60)] \
       + [dict(tp=v) for v in (0.04, 0.05, 0.08)] + [dict(sl=v) for v in (0.08, 0.12, 0.15)] + [dict(cool=60), dict(tp=None, sl=0.99, hold=120)]
for g in grid:
    p = dict(C, **g)
    nm = "E_exh_" + ("centre" if not g else "_".join(f"{a}{b}" for a, b in g.items()))
    ex = X_(dict(tp=p["tp"], sl=p["sl"], hold=p["hold"], cool=p["cool"]))
    V[nm] = only("expiry", (lambda p, ex: lambda c, k: fams.with_exits(fams.exh(c, k, p["z"], L=p["L"], back=p["back"]), ex))(p, ex))
for side in ("CE", "PE"):
    V[f"E_hurdle_{side}_h120"] = only("expiry", lambda c, k, side=side: [(i, side, "rnd", X_(dict(sl=0.99, tp=None, hold=120))) for i in range(600, 19200, 600)])
print(len(V), "variants", flush=True)
TT = S.run_many(V, "found", logf=os.path.join(HERE, "p4.log"))
rows = []
for v, T in TT.items():
    typ = ("expiry",) if v.startswith("E_") else ("normal",)
    R = S.score(v, T, "found", day_types=typ)
    arena.record("scalp", v, R, "p4 found only")
    rows.append(R)
pd.concat(rows, ignore_index=True).to_csv(os.path.join(HERE, "p4_grid.csv"), index=False)
pd.concat([T.assign(variant=v) for v, T in TT.items() if len(T)], ignore_index=True).to_parquet(os.path.join(HERE, "p4_trades.parquet"))
print("done", flush=True)
