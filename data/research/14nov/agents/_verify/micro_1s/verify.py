"""skeptic check of micro_1s gen_pushfade_k27_d10 (read-only on everything outside this folder).
pass 1: arena.evaluate on found / judged / window (pooled, both day types), trades saved here.
pass 2: one walk over the found + judged normal days: the generator shifted +30 s and +120 s, and two nulls with the
        idea's exact per-day trade count and per-day side sequence:
          U  uniform random signal seconds inside the idea's active hours (min..max of its signal seconds), 5 seeds
          J  each idea trade's own signal second jittered uniformly +-900 s (time-of-day matched), 5 seeds
        nulls are rejection-sampled until arena.run_day returns exactly the idea's count that day (<= 60 tries)."""
import os, sys, time, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

GEN = r"D:\ApexOptions\data\research\14nov\agents\micro_1s\gen_pushfade_k27_d10.py"
SEEDS = [11, 23, 37, 53, 71]
t0 = time.time()


def log(*a):
    print(f"[{time.time() - t0:7.0f}s]", *a, flush=True)


def ddays(split, typ="normal"):
    days = arena.sessions(split)
    return [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


# ── pass 1 ──────────────────────────────────────────────────────────────────────────────────────────────────────────
P1 = os.path.join(HERE, "trades_orig.parquet")
if not os.path.exists(P1):
    R = arena.evaluate(GEN, name="k27_d10", splits=("found", "judged", "window"), save=P1)
    R.to_csv(os.path.join(HERE, "R_orig.csv"), index=False)
    arena.report(R)
    log("pass 1 done")
T = pd.read_parquet(P1)
T = T.sort_values(["day", "i_in"]).reset_index(drop=True)

# memoize contract pricing per (day, K, side) in this process only (deterministic; shared files untouched)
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
FJ = {"found": ddays("found"), "judged": ddays("judged")}
TN = T[T.split.isin(["found", "judged"]) & ~T.day.map(arena.is_expiry)]
sig_i = TN.i_in.to_numpy() - 1
LO, HI = int(sig_i.min()), int(sig_i.max())
log("idea normal trades found+judged", len(TN), "active signal seconds", LO, HI, f"({LO / 3600 + 9.25:.2f}h..{HI / 3600 + 9.25:.2f}h after 0915 base)")
per = {d: (g.i_in.to_numpy() - 1, list(g.side)) for d, g in TN.groupby("day")}

out = {k: [] for k in ["d30", "d120"] + [f"U{s}" for s in SEEDS] + [f"J{s}" for s in SEEDS]}
miss = {k: 0 for k in out}
alldays = [d for sp in ("found", "judged") for d in FJ[sp]]
for n, d in enumerate(alldays):
    ctx = arena.context(d)
    if ctx is None:
        continue
    sg = gen(ctx) or []
    for sh in (30, 120):
        out[f"d{sh}"] += arena.run_day(ctx, [(s[0] + sh,) + tuple(s[1:]) for s in sg])
    if d in per:
        ii, sides = per[d]
        nd = len(ii)
        for s in SEEDS:
            for kind in ("U", "J"):
                rng = np.random.default_rng(s * 1000003 + int(d.replace("-", "")) * (1 if kind == "U" else 7))
                best = None
                for a in range(60):
                    if kind == "U":
                        x = np.sort(rng.integers(LO, HI + 1, nd))
                        sd = sides
                    else:
                        x = np.clip(ii + rng.integers(-900, 901, nd), LO, HI)
                        o = np.argsort(x, kind="stable"); x = x[o]; sd = [sides[k] for k in o]
                    tr = arena.run_day(ctx, [(int(x[k]), sd[k], f"null{kind}") for k in range(nd)])
                    if len(tr) == nd:
                        best = tr; break
                    if best is None or abs(len(tr) - nd) < abs(len(best) - nd):
                        best = tr
                if len(best) != nd:
                    miss[f"{kind}{s}"] += abs(len(best) - nd)
                out[f"{kind}{s}"] += best
    if n % 20 == 0:
        log("day", n, "of", len(alldays), d)

rows = []
for k, v in out.items():
    X = pd.DataFrame(v)
    X.to_parquet(os.path.join(HERE, f"trades_{k}.parquet"))
    for sp in ("found", "judged"):
        st = arena.stats(X, FJ[sp])
        rows.append(dict(run=k, split=sp, miss=miss[k], **st))
for sp in ("found", "judged"):
    rows.append(dict(run="orig", split=sp, miss=0, **arena.stats(TN, FJ[sp])))
S = pd.DataFrame(rows)
S.to_csv(os.path.join(HERE, "S_pass2.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(S.to_string(index=False))
log("done")
