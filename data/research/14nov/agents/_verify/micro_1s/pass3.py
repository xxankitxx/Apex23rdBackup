"""pass 3: a CONSISTENT re-run. Real-IV history for Nov-Dec 2025 sessions is being downloaded while this runs, which
switches judged days from model to real-IV pricing between runs (the agent's judged numbers and mine differ for that
reason). Here every run of a session uses ONE pricing mode fixed at the start of that session's iteration, and the
idea, its +30 / +120 s shifts and every null are priced in the same loop iteration.
  snap: mode = real-IV if the session's minute history exists now, else model (as arena does)
  mdl : model pricing on every normal session (no data-arrival dependence)
nulls (same per-day trade count as the idea under that pricing, rejection-sampled, <= 60 tries):
  U = uniform signal seconds in the idea's active hours, the idea's per-day side sequence
  G = uniform signal seconds in the idea's active hours, sides iid with the idea's overall CE share"""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

GEN = r"D:\ApexOptions\data\research\14nov\agents\micro_1s\gen_pushfade_k27_d10.py"
SEEDS = [11, 23, 37, 53, 71]
LO, HI = 369, 20649                      # the idea's signal seconds (pass 1: min..max over found + judged)
t0 = time.time()


def log(*a):
    print(f"[{time.time() - t0:7.0f}s]", *a, flush=True)


def ddays(split):
    days = arena.sessions(split)
    return [d for d in days if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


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
T1 = pd.read_parquet(os.path.join(HERE, "trades_orig.parquet"))
T1 = T1[T1.split.isin(["found", "judged"])]
PCE = float((T1.side == "CE").mean())
FJ = {"found": ddays("found"), "judged": ddays("judged")}
alldays = [d for sp in ("found", "judged") for d in FJ[sp]]
log("CE share", round(PCE, 3), "sessions", len(alldays))

out = {}
modes = []


def add(k, tr):
    out.setdefault(k, []).extend(tr)


def null(ctx, mode, nd, sides, kind, s, d):
    rng = np.random.default_rng(s * 1000003 + int(d.replace("-", "")) * (3 if kind == "G" else 1))
    best = None
    for a in range(60):
        x = np.sort(rng.integers(LO, HI + 1, nd))
        sd = sides if kind == "U" else list(np.where(rng.random(nd) < PCE, "CE", "PE"))
        tr = arena.run_day(ctx, [(int(x[k]), sd[k], "null" + kind) for k in range(nd)], mode)
        if len(tr) == nd:
            return tr, 0
        if best is None or abs(len(tr) - nd) < abs(len(best) - nd):
            best = tr
    return best, abs(len(best) - nd)


miss = {}
for n, d in enumerate(alldays):
    ctx = arena.context(d)
    if ctx is None:
        continue
    snap = "realiv" if arena.has_wx(d) else "model"
    modes.append(dict(day=d, snap=snap))
    sg = gen(ctx) or []
    for tagm, mode in (("snap", snap), ("mdl", "model")):
        base = arena.run_day(ctx, sg, mode)
        add(f"{tagm}_orig", base)
        for sh in ((30, 120) if tagm == "snap" else (30,)):
            add(f"{tagm}_d{sh}", arena.run_day(ctx, [(s[0] + sh,) + tuple(s[1:]) for s in sg], mode))
        nd = len(base)
        if nd:
            sides = [t["side"] for t in sorted(base, key=lambda t: t["i_in"])]
            for kind in (("U", "G") if tagm == "snap" else ("G",)):
                for s in SEEDS:
                    tr, m = null(ctx, mode, nd, sides, kind, s, d)
                    add(f"{tagm}_{kind}{s}", tr)
                    miss[f"{tagm}_{kind}{s}"] = miss.get(f"{tagm}_{kind}{s}", 0) + m
    if n % 30 == 0:
        log("day", n, "of", len(alldays), d)

pd.DataFrame(modes).to_csv(os.path.join(HERE, "pass3_modes.csv"), index=False)
rows = []
for k, v in out.items():
    X = pd.DataFrame(v)
    X.to_parquet(os.path.join(HERE, f"p3_{k}.parquet"))
    for sp in ("found", "judged"):
        rows.append(dict(run=k, split=sp, miss=miss.get(k, 0), **arena.stats(X, FJ[sp])))
S = pd.DataFrame(rows)
S.to_csv(os.path.join(HERE, "S_pass3.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(S.to_string(index=False))
M = pd.DataFrame(modes)
M["split"] = np.where(M.day.isin(FJ["found"]), "found", "judged")
print(M.groupby(["split", "snap"]).size())
log("done")
