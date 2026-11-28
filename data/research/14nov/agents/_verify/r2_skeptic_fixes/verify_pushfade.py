"""Skeptic check of gen_pushfade_k27_d10 (micro_1s push-count exhaustion fade).
Step A: arena.evaluate on found / judged / window (both day types), trades saved here.
Step B: one pass over the normal days: the idea, the idea shifted +30 s / +120 s, and two random nulls x 5 seeds
        (U: uniform seconds in the generator's active window; T: time-matched, drawn from the idea's own entry seconds
        pooled over found + judged, +- 600 s jitter). Each null day gets the idea's trade count and side mix.
Read-only on shared files; writes only in this folder. Single-threaded, one process."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time, zlib
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\micro_1s\gen_pushfade_k27_d10.py"
SPL = ("found", "judged", "window")
SEEDS = [11, 23, 37, 41, 59]
LO, HI = 60 * 5 + 59 + 10, 60 * 343 + 59 + 10        # the generator's reachable signal seconds (t1 = 20700)
t0 = time.time()


def log(*a):
    print(f"[{time.time() - t0:7.0f}s]", *a, flush=True)


# ── A. the harness itself ───────────────────────────────────────────────────────────────────────────────────────────
R = arena.evaluate(GEN, name="pushfade_k27_d10", splits=SPL, save=os.path.join(HERE, "trades_idea.parquet"))
R.to_csv(os.path.join(HERE, "R_evaluate.csv"), index=False)
arena.report(R)
log("evaluate done")
T0 = pd.read_parquet(os.path.join(HERE, "trades_idea.parquet"))

# ── B. one pass: delays and nulls ───────────────────────────────────────────────────────────────────────────────────
g = arena.load_gen(GEN)
_pc = {}
_orig_price = arena._price


def _price_memo(D, K, side, mode):          # same function, memoised per (day, K, side, mode): pricing is deterministic
    k = (D["day"], K, side, mode)
    if k not in _pc:
        _pc[k] = _orig_price(D, K, side, mode)
    return _pc[k]


arena._price = _price_memo

pool_sec = (T0[T0.split.isin(["found", "judged"])].i_in.to_numpy() - 1).astype(int)   # signal second = fill - 1


def null_day(ctx, target, rng, how):
    sides = list(target)
    if not sides:
        return []
    def draw(n):
        if how == "U":
            return rng.integers(LO, HI + 1, n)
        s = rng.choice(pool_sec, n) + rng.integers(-600, 601, n)
        return np.clip(s, LO, HI)
    want = {s: sides.count(s) for s in ("CE", "PE")}
    sig = [(int(t), s, "null") for t, s in zip(draw(len(sides)), rng.permutation(sides))]
    tr = arena.run_day(ctx, sig)
    for _ in range(40):
        have = {s: sum(1 for t in tr if t["side"] == s) for s in ("CE", "PE")}
        miss = [s for s in ("CE", "PE") for _k in range(max(0, want[s] - have[s]))]
        if len(tr) >= len(sides) or not miss:
            break
        sig += [(int(t), s, "null") for t, s in zip(draw(len(miss)), miss)]
        tr = arena.run_day(ctx, sig)
    tr = sorted(tr, key=lambda t: t["i_in"])[:len(sides)]
    return tr


rows = {k: [] for k in ["base", "d30", "d120"] + [f"{h}{s}" for h in "UT" for s in SEEDS]}
for sp in SPL:
    days = [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    for n, d in enumerate(days):
        ctx = arena.context(d)
        if ctx is None:
            continue
        _pc.clear()
        sig = g(ctx) or []
        base = arena.run_day(ctx, sig)
        for t in base:
            t["split"] = sp
        rows["base"] += base
        for dl in (30, 120):
            tr = arena.run_day(ctx, [(s[0] + dl,) + tuple(s[1:]) for s in sig])
            for t in tr:
                t["split"] = sp
            rows[f"d{dl}"] += tr
        target = [t["side"] for t in base]
        for h in "UT":
            for s in SEEDS:
                rng = np.random.default_rng(s * 1_000_003 + zlib.crc32(d.encode()) + (7 if h == "T" else 0))
                tr = null_day(ctx, target, rng, h)
                for t in tr:
                    t["split"] = sp; t["day"] = d
                rows[f"{h}{s}"] += tr
        if n % 15 == 0:
            log(sp, n, len(days), d)
    log("pass", sp, "done")

out = {}
for k, v in rows.items():
    df = pd.DataFrame(v)
    df.to_parquet(os.path.join(HERE, f"trades_{k}.parquet"))
    out[k] = df
json.dump({"LO": LO, "HI": HI, "seeds": SEEDS}, open(os.path.join(HERE, "pass_meta.json"), "w"))
log("all done")
