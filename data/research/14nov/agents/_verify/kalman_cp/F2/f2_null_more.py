"""extra random-entry null for F2 on NORMAL days (the claim), found + judged: 30 more seeds (1001..1030), same design as
f2_verify.py (per day: the idea's executed trade count, its sides permuted, uniform random seconds 600..20400, rejection
sampling). The idea is re-priced in the same pass so idea and null see the same data (history downloads are ongoing)."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\kalman_cp\F2"
GEN = r"D:\ApexOptions\data\research\14nov\agents\kalman_cp\gen_drift_reversal.py"
SEEDS = list(range(1001, 1031))
LO, HI = 600, 20400
gen = arena.load_gen(GEN)
_orig = arena._price; _PC = {}
def _cp(D, K, side, mode):
    key = (D["day"], K, side, mode)
    if key not in _PC:
        _PC[key] = _orig(D, K, side, mode)
    return _PC[key]
arena._price = _cp
t0 = time.time()
rows = {}
def add(v, ts, sp):
    for t in ts:
        t["split"] = sp
    rows.setdefault(v, []).extend(ts)
DD = {}
for sp in ("found", "judged"):
    DD[sp] = []
    for d in arena.sessions(sp):
        if arena.is_expiry(d) or d not in lab1s.meta():
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        DD[sp].append(d)
        idea = arena.run_day(ctx, gen(ctx) or [])
        add("idea", idea, sp)
        if idea:
            sides = [t["side"] for t in idea]; n = len(sides)
            for s in SEEDS:
                rng = np.random.default_rng(s * 1000003 + int(d.replace("-", "")))
                best = []
                for _ in range(100):
                    ts = np.sort(rng.integers(LO, HI + 1, size=n)); sd = rng.permutation(np.array(sides))
                    got = arena.run_day(ctx, [(int(a), str(b), "null") for a, b in zip(ts, sd)])
                    if len(got) > len(best):
                        best = got
                    if len(got) == n:
                        break
                add(f"null_{s}", best, sp)
        _PC.clear()
    print(sp, "done", f"{time.time() - t0:.0f}s", flush=True)
res = []
for v, ts in rows.items():
    T = pd.DataFrame(ts)
    for sp in ("found", "judged"):
        st = arena.stats(T[T.split == sp], DD[sp])
        res.append(dict(variant=v, split=sp, **st))
R = pd.DataFrame(res); R.to_csv(os.path.join(V, "res_null_more.csv"), index=False)
pd.concat([pd.DataFrame(v) for v in rows.values()]).to_parquet(os.path.join(V, "tr_null_more.parquet")) if False else None
for sp in ("found", "judged"):
    s = R[R.split == sp].set_index("variant"); i = s.loc["idea"]; n = s[s.index.str.startswith("null_")]
    print(sp, "sessions", int(i.sessions), "idea trades", int(i.trades), "pt", i.per_trade, "ds", i.day_sum, "| null n", len(n), "trades mean", n.trades.mean())
    for c in ("per_trade", "day_sum"):
        mu, sd = n[c].mean(), n[c].std(ddof=1)
        print(f"   {c}: null mean {mu:.2f} sd {sd:.2f} min {n[c].min():.2f} max {n[c].max():.2f} z {(i[c] - mu) / sd:.2f} "
              f"share of nulls >= idea {100 * (n[c] >= i[c]).mean():.1f}%")
print(f"total {time.time() - t0:.0f}s")
