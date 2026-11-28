"""Skeptic verification of F2 drift-reversal book (kalman_cp/gen_drift_reversal.py).
Step 1: arena.evaluate on found, judged, window (both day types), trades saved.
Step 2: one pass over the same days: idea, delay +30 s / +120 s (every signal shifted), opposite side, the two parts
alone (a = Kalman start, normal days only; b = CUSUM flip), and a random-entry null matched per day to the idea's
EXECUTED trades (same count, same sides permuted, uniform random seconds in the idea's active hours 600..20400, capped
at the harness t1 on expiry days), seeds 101,202,303,404,505; rejection sampling (up to 100 draws) so the count matches.
All priced through arena.run_day exactly as the idea."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\kalman_cp")
import numpy as np, pandas as pd
import arena, lab1s, kcp
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\kalman_cp\F2"
GEN = r"D:\ApexOptions\data\research\14nov\agents\kalman_cp\gen_drift_reversal.py"
SPL = ("found", "judged", "window")
SEEDS = [int(x) for x in os.environ.get("SEEDS", "101,202,303,404,505").split(",")]
STEP1 = os.environ.get("STEP1", "1") == "1"
TAG = os.environ.get("TAG", "")
LO, HI = 600, 20400
t0 = time.time()

if STEP1:
    R = arena.evaluate(GEN, name="F2_rerun", splits=SPL, save=os.path.join(V, "tr_eval.parquet"))
    arena.report(R)
    R.to_csv(os.path.join(V, "res_eval.csv"), index=False)
    print("step1", round(time.time() - t0), "s", flush=True)

gen = arena.load_gen(GEN)
_orig = arena._price
_PC = {}
def _cp(D, K, side, mode):
    key = (D["day"], K, side, mode)
    if key not in _PC:
        _PC[key] = _orig(D, K, side, mode)
    return _PC[key]
arena._price = _cp


def ddays(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


out = {}
def add(v, ts, sp):
    for t in ts:
        t["split"] = sp
    out.setdefault(v, []).extend(ts)


def null_day(ctx, sides, rng, hi, tries=100):
    n = len(sides); best = []
    for _ in range(tries):
        ts = np.sort(rng.integers(LO, hi + 1, size=n))
        sd = rng.permutation(np.array(sides))
        got = arena.run_day(ctx, [(int(a), str(b), "null") for a, b in zip(ts, sd)])
        if len(got) > len(best):
            best = got
        if len(got) == n:
            break
    return best


need = 0; miss = {s: 0 for s in SEEDS}
for sp in SPL:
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
        if not TAG:
            for dl in (30, 120):
                add(f"delay{dl}", arena.run_day(ctx, [(int(s[0]) + dl, s[1], s[2]) for s in sig]), sp)
            add("oppside", arena.run_day(ctx, [(int(s[0]), "PE" if s[1] == "CE" else "CE", s[2]) for s in sig]), sp)
            sb = kcp.sig_cusum(ctx, s=15, k=0.25, h=6.0, mode="flip")
            add("part_b_cusum", arena.run_day(ctx, sb), sp)
            if not ctx["D"]["dte0"]:
                sa = kcp.sig_kts(ctx, s=15, tau=40, h=2.0)
                add("part_a_kalman", arena.run_day(ctx, sa), sp)
        if idea:
            sides = [t["side"] for t in idea]
            hi = min(HI, arena.EXP["t1"] if ctx["D"]["dte0"] else arena.NORM["t1"])
            need += len(idea)
            for s in SEEDS:
                rng = np.random.default_rng(s * 1000003 + int(d.replace("-", "")))
                got = null_day(ctx, sides, rng, hi)
                miss[s] += len(idea) - len(got)
                add(f"null_{s}", got, sp)
        _PC.clear()
    print(sp, "done", f"{time.time() - t0:.0f}s", flush=True)
print("null trades needed", need, "missed per seed", miss, flush=True)

C = arena.champion_trades()
res = []
for v, ts in out.items():
    T = pd.DataFrame(ts)
    T.to_parquet(os.path.join(V, f"tr{TAG}_{v}.parquet"))
    for sp in SPL:
        for typ in ("normal", "expiry", "both"):
            days = ddays(sp, "normal") + ddays(sp, "expiry") if typ == "both" else ddays(sp, typ)
            Tt = T[T.day.isin(days) & (T.split == sp)] if len(T) else T
            st = arena.stats(Tt, days)
            Ct = C[C.day.isin(days)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            st["pooled_gain"] = round(arena.stats(both, days).get("day_sum", 0) - arena.stats(Ct, days).get("day_sum", 0), 1)
            if len(Tt):
                st["pe_share"] = round(100 * (Tt.side == "PE").mean(), 1)
            res.append(dict(variant=v, split=sp, days_type=typ, **st))
R2 = pd.DataFrame(res)
R2.to_csv(os.path.join(V, f"res{TAG}_tests.csv"), index=False)
pd.set_option("display.width", 250)
print(R2[["variant", "split", "days_type", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain", "pe_share"]].to_string(index=False))
print(f"total {time.time() - t0:.0f}s")
