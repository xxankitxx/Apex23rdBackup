"""skeptic checks of ml_A (frozen mirrored ridge per time-of-day block):
  * idea (re-run inside this pass, must equal v1_repro),
  * delay: every signal shifted +30 s and +120 s,
  * side flip: same seconds, opposite side (extra evidence on the direction call),
  * random null U: per day the SAME count and side multiset as the idea's executed trades, uniform random seconds in the
    idea's active hours (959 .. 20639 = the idea's first and last decision second), 5 fixed seeds,
  * random null B (block-matched, stricter): each executed trade keeps its side and gets a random second inside its own
    time-of-day block (B1 5-44, B2 45-134, B3 135-254, B4 255-344 minutes), 5 fixed seeds.
Nulls use rejection sampling (up to TRIES draws) for an exact count, then a fill step that inserts the missing trades at
random free seconds. Priced through arena.run_day exactly as the idea (price series cached per day, K, side, mode)."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\ml_linear"
GEN = r"D:\ApexOptions\data\research\14nov\agents\ml_linear\gen_A.py"
gen = arena.load_gen(GEN)
SEEDS = [11, 23, 37, 41, 53]
LO, HI = 959, 20639
BLK = {"ml_B1": (5 * 60, 44 * 60 + 59), "ml_B2": (45 * 60, 134 * 60 + 59), "ml_B3": (135 * 60, 254 * 60 + 59),
       "ml_B4": (255 * 60, 344 * 60 + 59)}
TRIES = 150

_orig_price = arena._price
_PC = {}
def _cached_price(D, K, side, mode):
    key = (D["day"], K, side, mode)
    if key not in _PC:
        _PC[key] = _orig_price(D, K, side, mode)
    return _PC[key]
arena._price = _cached_price


def ddays(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


out = {}
def add(v, ts, sp):
    for t in ts:
        t["split"] = sp
    out.setdefault(v, []).extend(ts)


def sigs_of(trs):
    return [(int(t["i_in"]) - 1, t["side"], "null") for t in trs]


def draw(rng, spec):
    """spec: list of (side, lo, hi). Returns a sorted signal list."""
    s = [(int(rng.integers(lo, hi + 1)), side, "null") for side, lo, hi in spec]
    return sorted(s, key=lambda x: x[0])


def null_day(ctx, spec, rng):
    n = len(spec); best = []
    for _ in range(TRIES):
        perm = rng.permutation(len(spec))
        sp = [spec[j] for j in perm]
        got = arena.run_day(ctx, draw(rng, sp))
        if len(got) > len(best):
            best = got
        if len(got) == n:
            return best, 0
    # fill: insert each missing (side, window) at a random free second
    have = [t["side"] for t in best]
    missing = list(spec)
    for s in have:                                   # remove one spec entry per executed side
        for j, m in enumerate(missing):
            if m[0] == s:
                missing.pop(j); break
    for side, lo, hi in missing:
        for _ in range(200):
            cand = sorted(sigs_of(best) + [(int(rng.integers(lo, hi + 1)), side, "null")], key=lambda x: x[0])
            got = arena.run_day(ctx, cand)
            if len(got) == len(best) + 1:
                best = got; break
    return best, n - len(best)


t0 = time.time()
miss = {f"{k}_{s}": 0 for k in ("nullU", "nullB") for s in SEEDS}; need = 0
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        idea = arena.run_day(ctx, sig)
        add("idea", idea, sp)
        for dl in (30, 120):
            add(f"delay{dl}", arena.run_day(ctx, [(int(s[0]) + dl, s[1], s[2]) for s in sig]), sp)
        add("flip", arena.run_day(ctx, [(int(s[0]), "PE" if s[1] == "CE" else "CE", s[2]) for s in sig]), sp)
        if idea:
            need += len(idea)
            specU = [(t["side"], LO, HI) for t in idea]
            specB = [(t["side"],) + BLK[t["tag"]] for t in idea]
            for s in SEEDS:
                base = s * 100003 + int(d.replace("-", ""))
                got, m = null_day(ctx, specU, np.random.default_rng(base))
                miss[f"nullU_{s}"] += m; add(f"nullU_{s}", got, sp)
                got, m = null_day(ctx, specB, np.random.default_rng(base + 7))
                miss[f"nullB_{s}"] += m; add(f"nullB_{s}", got, sp)
        _PC.clear()
    print(sp, "done", f"{time.time() - t0:.0f}s", flush=True)
print("null trades needed", need, "missed", miss, flush=True)
json.dump(dict(need=need, miss=miss), open(os.path.join(V, "v2_miss.json"), "w"))

C = arena.champion_trades()
res = []
for v, ts in out.items():
    T = pd.DataFrame(ts)
    T.to_parquet(os.path.join(V, f"tr_{v}.parquet"))
    for sp in ("found", "judged", "window"):
        for typ in ("normal", "expiry"):
            days = ddays(sp, typ)
            Tt = T[T.day.isin(days) & (T.split == sp)] if len(T) else T
            st = arena.stats(Tt, days)
            Ct = C[C.day.isin(days)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            st["pooled_gain"] = round(arena.stats(both, days).get("day_sum", 0) - arena.stats(Ct, days).get("day_sum", 0), 1)
            if len(Tt):
                st["pe_share"] = round(100 * (Tt.side == "PE").mean(), 1)
            res.append(dict(variant=v, split=sp, days_type=typ, **st))
R = pd.DataFrame(res)
R.to_csv(os.path.join(V, "res_tests.csv"), index=False)
pd.set_option("display.width", 250)
cols = ["variant", "split", "days_type", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain", "pe_share"]
print(R[[c for c in cols if c in R]][R.days_type == "normal"].to_string(index=False))
print(f"{time.time() - t0:.0f}s")
