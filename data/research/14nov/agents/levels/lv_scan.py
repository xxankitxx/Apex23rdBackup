"""levels: score a batch of lv_gen variants on ONE split in ONE pass over the sessions, through the arena's own
run_day / stats / pool (only the per-day contract pricing is memoised across variants), and record EVERY variant with
arena.record (the multiple-testing log). Rows are shaped like arena.evaluate's.
    py -3.13 lv_scan.py batch1            (found split; tuning)
    py -3.13 lv_scan.py final judged      (finalists, once)"""
import os, sys, json, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
import lv_gen
from lv_batches import BATCHES

batch = sys.argv[1]
SPLIT = sys.argv[2] if len(sys.argv) > 2 else "found"
assert SPLIT != "holdout"
V = BATCHES[batch]
_orig = arena._price
_pc = {}


def _cached(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _pc:
        _pc[k] = _orig(D, K, side, mode)
    return _pc[k]


arena._price = _cached
gens = {n: (lv_gen.make(p) if isinstance(p, dict) else arena.load_gen(p)) for n, p in V.items()}
days = arena.sessions(SPLIT)
TR = {n: [] for n in V}
t0 = time.time()
for j, d in enumerate(days):
    typ = "expiry" if arena.is_expiry(d) else "normal"
    if typ == "expiry" and not arena.has_wx(d):
        continue
    ctx = arena.context(d)
    if ctx is None:
        continue
    _pc.clear()
    for n, g in gens.items():
        TR[n] += arena.run_day(ctx, g(ctx) or [])
    if j % 20 == 0:
        print(j, d, f"{time.time() - t0:.0f} s", flush=True)
print(f"pass over {len(days)} sessions: {time.time() - t0:.0f} s", flush=True)
C = arena.champion_trades()
rows = []
os.makedirs(os.path.join(HERE, "trades"), exist_ok=True)
for n in V:
    T = pd.DataFrame(TR[n])
    R = []
    for typ in ("normal", "expiry"):
        dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
              and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
        Tt = T[T.day.isin(dd)] if len(T) else T
        r = dict(idea=n, split=SPLIT, days=typ, **arena.stats(Tt, dd))
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                 pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        R.append(r)
    R = pd.DataFrame(R)
    arena.record("levels", n, R, note=f"{batch}/{SPLIT}: " + json.dumps(V[n], default=str))
    rows.append(R)
    if len(T):
        T.to_parquet(os.path.join(HERE, "trades", f"{batch}_{SPLIT}_{n}.parquet"))
A = pd.concat(rows, ignore_index=True)
A.to_csv(os.path.join(HERE, f"scan_{batch}_{SPLIT}.csv"), index=False)
arena.report(A)
