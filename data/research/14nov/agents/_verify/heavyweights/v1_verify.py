"""skeptic check of heavyweights/gen_thrust.py (thrust_fade_N_W5_B0.6_A).
Stage 1: arena.evaluate on found / judged / window (both day types), trades saved here.
Stage 2: one pass over the found + judged normal sessions with captured data: the idea, delay 30 s / 120 s, the
flipped side (follow), and a random null (same trades per day, same side mix per day, random seconds 09:25..14:59)
for 5 fixed seeds. Read-only outside this folder: s44_wxfeat.one is replaced by a no-op so no feature file is built."""
import os, sys, time, json
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import s44_wxfeat
s44_wxfeat.one = lambda day: (day, "skip")          # never write shared feature files
import arena, lab1s
from apex import fastlab as FL

OUT = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\heavyweights\gen_thrust.py"
SEEDS = [11, 23, 37, 41, 53]
T_LO, T_HI = 60 * 10 + 59, 60 * 344 + 59             # the idea's active seconds (09:25:59 .. 14:59:59)
t0 = time.time()


def log(*a):
    print(f"[{time.time() - t0:7.1f}s]", *a, flush=True)


# ── stage 1 ──
R = arena.evaluate(GEN, name="thrust_fade_N_W5_B0.6_A", save=os.path.join(OUT, "tr_eval.parquet"))
arena.report(R)
R.to_csv(os.path.join(OUT, "res_eval.csv"), index=False)
log("stage 1 done")

# ── stage 2 ──
gen = arena.load_gen(GEN)


def split_days(sp):
    days = arena.sessions(sp)
    return [d for d in days if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def light_ctx(day):
    D = lab1s.session(day, fwd=FL.load_day(day)["fwd"].copy()) if day in arena.REC else lab1s.session(day)
    if D is None:
        return None
    return dict(day=day, D=D, M=arena._minute_feats(day))


rows = []
SPL = {sp: split_days(sp) for sp in ("found", "judged")}
for sp, days in SPL.items():
    for d in days:
        if not os.path.exists(os.path.join(arena.FE, f"{d}.parquet")):
            continue
        ctx = light_ctx(d)
        if ctx is None or ctx["M"] is None:
            continue
        sig = gen(ctx) or []
        idea = arena.run_day(ctx, sig)
        for t in idea:
            rows.append(dict(t, var="idea", split=sp))
        for dl in (30, 120):
            for t in arena.run_day(ctx, [(i + dl, s, g, e) for i, s, g, e in sig]):
                rows.append(dict(t, var=f"delay{dl}", split=sp))
        flip = [(i, "CE" if s == "PE" else "PE", g, e) for i, s, g, e in sig]
        for t in arena.run_day(ctx, flip):
            rows.append(dict(t, var="flip", split=sp))
        k = len(idea)
        if k:
            sides = [t["side"] if "side" in t else None for t in idea]
            if sides[0] is None:
                sides = [s for (_, s, _, _) in sorted(sig)][:k]
            for seed in SEEDS:
                rng = np.random.default_rng([seed, int(d.replace("-", ""))])
                best = None
                for att in range(400):
                    ii = np.sort(rng.integers(T_LO, T_HI + 1, size=k))
                    ss = list(rng.permutation(sides))
                    tr = arena.run_day(ctx, [(int(a), b, "null", {}) for a, b in zip(ii, ss)])
                    if len(tr) == k:
                        best = tr; break
                    if best is None or len(tr) > len(best):
                        best = tr
                for t in best:
                    rows.append(dict(t, var=f"null{seed}", split=sp, att=att))
    log("stage 2", sp, "done")

T = pd.DataFrame(rows)
T.to_parquet(os.path.join(OUT, "tr_tests.parquet"))
out = []
for var, g in T.groupby("var"):
    for sp, days in SPL.items():
        s = arena.stats(g[g.split == sp], days)
        out.append(dict(var=var, split=sp, **s))
S = pd.DataFrame(out)
S.to_csv(os.path.join(OUT, "res_tests.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(S.to_string(index=False))
log("all done")
