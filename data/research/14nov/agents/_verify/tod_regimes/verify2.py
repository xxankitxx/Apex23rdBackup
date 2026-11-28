"""Null C (the fair one): the side-preserving nulls of verify.py leak direction (a random entry BEFORE the idea's signal
second still gets the side that signal chose from the later move: it flatters the follow null and punishes the fade
null). Null C: per day the idea's realised count per regime window, entry second uniform in that window, side a coin
with the idea's own CE share for that regime (fa_S10 0.552, fo_S60 0.417, all its trades), each entry priced
independently. The idea is recomputed in the same pass (the shared minute-history folder grew during verify.py)."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

OUT = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\tod_regimes\gen_tod_minimal.py"
SEEDS = [11, 23, 37, 51, 73]
WIN = {"fa_S10": (1800, 13500), "fo_S60": (13500, 18900)}
PCE = {"fa_S10": 0.552, "fo_S60": 0.417}
arena._minute_feats = lambda day: None
_orig_price = arena._price
_PC = {}


def _price_memo(D, K, side, mode):
    k = (D["day"], float(K), side, mode)
    if k not in _PC:
        if len(_PC) > 400:
            _PC.clear()
        _PC[k] = _orig_price(D, K, side, mode)
    return _PC[k]


arena._price = _price_memo
gen = arena.load_gen(GEN)
t0 = time.time()
days = []
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp):
        if d not in days:
            days.append(d)
V = {k: [] for k in ["idea2"] + [f"rnd{s}" for s in SEEDS]}
for n_, d in enumerate(days):
    if arena.is_expiry(d) and not arena.has_wx(d):
        continue
    ctx = arena.context(d)
    if ctx is None:
        continue
    T = arena.run_day(ctx, gen(ctx) or [])
    V["idea2"] += T
    if not T:
        continue
    dk = int(d.replace("-", ""))
    for s in SEEDS:
        rng = np.random.default_rng([s, dk, 7])
        for t in T:
            tag = t["tag"]; a, b = WIN[tag]
            for _ in range(50):
                side = "CE" if rng.random() < PCE[tag] else "PE"
                tt = arena.run_day(ctx, [(int(rng.integers(a, b)), side, "null_" + tag)])
                if tt:
                    V[f"rnd{s}"] += tt
                    break
    if n_ % 40 == 0:
        print(n_, d, "secs", round(time.time() - t0), flush=True)
for k, v in V.items():
    pd.DataFrame(v).to_parquet(os.path.join(OUT, f"var_{k}.parquet"))
print("done secs", round(time.time() - t0), flush=True)
