"""failed_brk 02: one pass over a split: every raw failed-break event, each priced as a standalone trade through the
arena's own run_day under four exit ladders (E0 default, E1 30-min clock, E2 structural trail, E3 reversion target).
Pricing is memoised per (day, strike, side). Tuning split only (found)."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, fb_lib
from apex import fastlab as FL

SPLIT = sys.argv[1] if len(sys.argv) > 1 else "found"
assert SPLIT == "found"
_orig = arena._price; _pc = {}


def _cached(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _pc:
        _pc[k] = _orig(D, K, side, mode)
    return _pc[k]


arena._price = _cached


def opt_at(D, i, side, dt):
    K = arena.pick_strike(D, i, side, dt)
    if K is None:
        return None
    F, T, s, call = float(D["fwd"][i]), float(D["T"][i]), float(D["iv"]), side == "CE"
    p = float(FL.b76(F, K, T, s, call)); dl, gm, th = FL.greeks(F, K, T, s, call)
    return dict(K=K, p=p, d=abs(float(dl)), g=float(gm))


def tp_of(o, Z, lo=0.03, hi=3.0):
    return float(np.clip((o["d"] * Z + 0.5 * o["g"] * Z * Z) / o["p"], lo, hi))


def exits(D, e):
    ex = {"E0": {}, "E1": dict(hold=1800), "E2": dict(trail=float(np.clip(e["P"] + e["c"] + 4.0, 8.0, 40.0)))}
    if D["dte0"]:
        ex["E3"] = dict(hold=2700)
    else:
        o = opt_at(D, e["k"], e["side"], arena.NORM["dt"])
        ex["E3"] = dict(sl=0.25, hold=2700, trail=fb_lib.NO, floor=None)
        if o:
            ex["E3"]["tp"] = tp_of(o, max(0.6 * e["depth"] - e["c"], 8.0))
    return ex


days = arena.sessions(SPLIT)
rows = []; t0 = time.time()
for n, d in enumerate(days):
    if arena.is_expiry(d) and not arena.has_wx(d):
        continue
    ctx = arena.context(d)
    if ctx is None:
        continue
    _pc.clear()
    D = ctx["D"]
    memo = {}
    for e in fb_lib.raw_events(ctx):
        e["day"] = d
        for nm, ex in exits(D, e).items():
            key = (e["k"], e["side"], tuple(sorted(ex.items())))
            if key not in memo:
                tr = arena.run_day(ctx, [(e["k"], e["side"], "fb", ex)])
                memo[key] = tr[0] if tr else None
            t = memo[key]
            e[f"ret_{nm}"] = t["ret"] if t else np.nan
            e[f"io_{nm}"] = t["i_out"] if t else -1
            e[f"why_{nm}"] = t["why"] if t else ""
            if nm == "E0" and t:
                e.update(i_in=t["i_in"], K=t["K"], price=t["price"])
        e["ex2_trail"] = exits(D, e)["E2"]["trail"]; e["ex3_tp"] = exits(D, e)["E3"].get("tp", np.nan)
        rows.append(e)
    if n % 10 == 0:
        print(n, d, len(rows), f"{time.time() - t0:.0f} s", flush=True)
E = pd.DataFrame(rows)
E.to_parquet(os.path.join(HERE, f"events_{SPLIT}.parquet"))
print(len(E), "events", f"{time.time() - t0:.0f} s")
