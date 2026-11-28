"""independent skeptic check of squeeze/gen_xfade.py (day-extreme break fade).

One pass of arena.evaluate (found, judged, window; pooled with the champion, as the claim). The generator handed to
evaluate is a wrapper that returns the idea's own signals unchanged and, as a side effect on the same ctx, prices:
  * delay 30 s / 120 s: every signal shifted later, re-run through arena.run_day (one position at a time);
  * random nulls (5 seeds): per day the SAME number of executed trades and the SAME sides as the idea, entry seconds
    random (a) uniform over the idea's active hours, (b) time-of-day matched (drawn from the idea's pooled entry
    seconds of the split, +- 600 s jitter); same exits as the idea; built trade by trade so none overlap (cool 60 s).
ctx["M"] is not used by the idea, so arena._minute_feats is stubbed to None (no feature files are built or written).
Writes only into this folder."""
import sys, os, json, time, pickle
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\squeeze"
GEN = r"D:\ApexOptions\data\research\14nov\agents\squeeze\gen_xfade.py"
SEEDS = [11, 23, 37, 51, 73]
DELAYS = [30, 120]
LOG = open(os.path.join(OUT, "verify.log"), "a", encoding="utf-8")


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


arena._minute_feats = lambda day: None          # the idea never reads ctx["M"]

base_gen = arena.load_gen(GEN)
import importlib.util
spec = importlib.util.spec_from_file_location("xf_mod", GEN); XM = importlib.util.module_from_spec(spec); spec.loader.exec_module(XM)
EXITS = dict(XM.EXITS)

# time-of-day sampling pools from the claimant's own saved trades (only as a sampling distribution of entry seconds)
SQ = r"D:\ApexOptions\data\research\14nov\agents\squeeze"
_tf = pd.read_parquet(os.path.join(SQ, "trades_xfade_found.parquet"))
_tj = pd.read_parquet(os.path.join(SQ, "trades_xfade_judged_window.parquet"))
POOL = {"found": (_tf.i_in.to_numpy() - 1)}
POOL["judged"] = _tj[_tj.split == "judged"].i_in.to_numpy() - 1
POOL["window"] = _tj[_tj.split == "window"].i_in.to_numpy() - 1
LO, HI = 300, arena.NORM["t1"]                   # the generator fires from W=300 s; the harness stops at t1

SPLIT_OF = {}
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp):
        SPLIT_OF[d] = sp

VAR = {f"d{dl}": [] for dl in DELAYS}
for s in SEEDS:
    VAR[f"nu{s}"] = []; VAR[f"nt{s}"] = []
BASE = []
NDAY = {}
t0 = time.time(); nd = [0]


def null_day(ctx, n, sides, rng, sampler, tag):
    acc = []
    for side in rng.permutation(sides):
        for _ in range(300):
            i = int(sampler(rng))
            if i < LO or i > HI:
                continue
            if any((s <= i and i < o + 60) for s, o in acc):
                continue
            t = arena.run_day(ctx, [(i, side, tag, dict(EXITS))])
            if not t:
                continue
            t = t[0]
            if any((s > i and s < t["i_out"] + 60) for s, o in acc):
                continue
            acc.append((i, t["i_out"])); t["i_sig"] = i
            yield t
            break


def wrapped(ctx):
    sig = base_gen(ctx) or []
    D = ctx["D"]; day = ctx["day"]
    if D["dte0"] or not sig:
        return sig
    sp = SPLIT_OF.get(day, "?")
    T = arena.run_day(ctx, sig)
    BASE.extend(T)
    for dl in DELAYS:
        sh = [(int(s[0]) + dl,) + tuple(s[1:]) for s in sig]
        VAR[f"d{dl}"].extend(arena.run_day(ctx, sh))
    n = len(T); sides = [t["side"] for t in T]
    NDAY[day] = (n, sides.count("CE"), sides.count("PE"))
    if n:
        pool = POOL.get(sp, POOL["found"])
        for k, s in enumerate(SEEDS):
            key = int(day.replace("-", "")) * 1000 + s
            r1 = np.random.default_rng(key); r2 = np.random.default_rng(key + 7)
            VAR[f"nu{s}"].extend(null_day(ctx, n, sides, r1, lambda r: r.integers(LO, HI + 1), "nullU"))
            VAR[f"nt{s}"].extend(null_day(ctx, n, sides, r2, lambda r: pool[r.integers(len(pool))] + r.integers(-600, 601), "nullT"))
    nd[0] += 1
    if nd[0] % 10 == 0:
        log(f"{nd[0]} normal days with signals, {time.time() - t0:.0f}s, base trades {len(BASE)}")
    return sig


R = arena.evaluate(wrapped, name="xfade_reverify", splits=("found", "judged", "window"))
arena.report(R)
R.to_csv(os.path.join(OUT, "repro_evaluate.csv"), index=False)
log(R.to_string())

pickle.dump(dict(BASE=BASE, VAR=VAR, NDAY=NDAY), open(os.path.join(OUT, "verify_trades.pkl"), "wb"))
log(f"done in {time.time() - t0:.0f}s")
