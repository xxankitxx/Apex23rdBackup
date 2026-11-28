"""Skeptic re-run of tod_minimal (agents/tod_regimes/gen_tod_minimal.py).

Read-only on shared files: arena._minute_feats is replaced by a read-only stub (the generator never reads ctx["M"],
and the stock helper can WRITE a missing feature file into the shared hist_wx/feat folder). Pricing is memoised per
(day, K, side, mode) so the null's many re-runs reprice nothing; results are identical to arena.run_day.

Phase A: arena.evaluate on found, judged, window (normal + expiry), pooled with the cached champion.
Phase B: per-day loop: the idea (must equal A), delays +30 s / +120 s, and two random nulls x 5 seeds:
  null_ind  : the idea's realised trades per day, same count, same side, same regime window (fade 09:45-13:00 /
              follow 13:00-14:30), each entered at a uniformly random second in that window, priced independently
              (no outcome conditioning).
  null_seq  : the same items, but entered through the harness's one-position rule: rejection sampling until the
              realised count equals the idea's (up to 400 draws; else the draw with the most trades).
"""
import os, sys, time, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

OUT = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\tod_regimes\gen_tod_minimal.py"
SEEDS = [11, 23, 37, 51, 73]
WIN = {"fa_S10": (1800, 13500), "fo_S60": (13500, 18900)}

arena._minute_feats = lambda day: None          # read-only; the generator is price-only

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

# ── Phase A ──────────────────────────────────────────────────────────────────────────────────────────────────────────
R = arena.evaluate(gen, name="tod_minimal", splits=("found", "judged", "window"), save=os.path.join(OUT, "rerun_trades.parquet"))
R.to_csv(os.path.join(OUT, "rerun_evaluate.csv"), index=False)
arena.report(R)
print("phase A secs", round(time.time() - t0), flush=True)

# ── Phase B ──────────────────────────────────────────────────────────────────────────────────────────────────────────
days = []
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp):
        if d not in days:
            days.append(d)

V = {k: [] for k in ["idea", "d30", "d120"] + [f"ind{s}" for s in SEEDS] + [f"seq{s}" for s in SEEDS]}
seqmiss = 0; seqitems = 0
for n_, d in enumerate(days):
    typ = "expiry" if arena.is_expiry(d) else "normal"
    if typ == "expiry" and not arena.has_wx(d):
        continue
    ctx = arena.context(d)
    if ctx is None:
        continue
    sig = gen(ctx) or []
    T = arena.run_day(ctx, sig)
    V["idea"] += T
    V["d30"] += arena.run_day(ctx, [(s[0] + 30,) + tuple(s[1:]) for s in sig])
    V["d120"] += arena.run_day(ctx, [(s[0] + 120,) + tuple(s[1:]) for s in sig])
    items = [(t["tag"], t["side"]) for t in T]
    if not items:
        continue
    dk = int(d.replace("-", ""))
    for s in SEEDS:
        rng = np.random.default_rng([s, dk])
        # independent random entries
        for tag, side in items:
            a, b = WIN[tag]
            for _ in range(50):
                i = int(rng.integers(a, b))
                tt = arena.run_day(ctx, [(i, side, "null_" + tag)])
                if tt:
                    V[f"ind{s}"] += tt
                    break
        # count-matched through the one-position rule
        best = []
        for _ in range(400):
            sg = sorted([(int(rng.integers(*WIN[tag])), side, "null_" + tag) for tag, side in items], key=lambda x: x[0])
            tt = arena.run_day(ctx, sg)
            if len(tt) > len(best):
                best = tt
            if len(tt) == len(items):
                break
        seqitems += len(items); seqmiss += len(items) - len(best)
        V[f"seq{s}"] += best
    if n_ % 20 == 0:
        print(n_, d, "secs", round(time.time() - t0), flush=True)

for k, v in V.items():
    pd.DataFrame(v).to_parquet(os.path.join(OUT, f"var_{k}.parquet"))
print("seq null items", seqitems, "missing", seqmiss)
print("phase B secs", round(time.time() - t0), flush=True)
