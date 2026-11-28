"""Third stage: (1) the harness's forward is the future minus the FULL-DAY median basis (h4.py); the generator uses that
forward to decide which strikes are 'above the price'. Shift the generator's view of the forward by +-5 / +-10 points
(pricing untouched) to see whether the day-level basis matters. (2) judged on the claim's own 12 sessions."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\oi_flow"
GEN = r"D:\ApexOptions\data\research\14nov\agents\oi_flow\gen_cwab_h1800.py"
g = arena.load_gen(GEN)
DD = json.load(open(os.path.join(OUT, "days.json")))
claim_j = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\oi_flow\res\FINAL1_cwab_hold1800_judged.parquet")
print("claim judged trade days:", sorted(claim_j.day.unique()), len(claim_j))
print("my judged days:", DD["judged"])
_orig = arena._price; _PM = {}


def pm(D, K, side, mode):
    k = (D["day"], float(K), side, mode)
    if k not in _PM:
        _PM[k] = _orig(D, K, side, mode)
    return _PM[k]


arena._price = pm
rows = []
for sp in ("found", "judged", "window"):
    for d in DD[sp]:
        _PM.clear()
        ctx = arena.context(d)
        for sh in (-10, -5, 0, 5, 10):
            D2 = dict(ctx["D"]); D2["fwd"] = np.asarray(ctx["D"]["fwd"], float) + sh
            sig = g(dict(ctx, D=D2))
            for t in arena.run_day(ctx, sig):
                rows.append(dict(day=d, split=sp, shift=sh, ret=t["ret"], i_in=t["i_in"]))
        print(sp, d, flush=True)
T = pd.DataFrame(rows)
T.to_parquet(os.path.join(OUT, "basis_sens_trades.parquet"))
for sh in (-10, -5, 0, 5, 10):
    x = T[T["shift"] == sh]
    print("shift", sh, {sp: {k: v for k, v in arena.stats(x[x.split == sp], DD[sp]).items() if k in ("trades", "per_trade", "day_sum", "t")} for sp in ("found", "judged", "window")})
mine = pd.read_parquet(os.path.join(OUT, "base_trades.parquet"))
mj = mine[mine.split == "judged"]
cd = sorted(claim_j.day.unique())
extra = sorted(set(DD["judged"]) - set(claim_j.day.unique()))
print("judged days with my trades but no claim trades:", sorted(set(mj.day) - set(cd)))
# the claim's 12 sessions = my 13 minus the session(s) the claim could not see
for drop in extra:
    days12 = [d for d in DD["judged"] if d != drop]
    s = arena.stats(mj[mj.day.isin(days12)], days12)
    print("judged without", drop, {k: s[k] for k in ("sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t")})
