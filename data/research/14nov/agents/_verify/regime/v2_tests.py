"""skeptic checks of F1 HMM calm-fade: delay (+30 s, +120 s), side-flip (same seconds, opposite side), and a random-entry
null matched to the idea's EXECUTED trades per day (same count, same sides), uniform random seconds inside the idea's
active hours (its signals fire at 60m+59 for m in 20..344, i.e. seconds 1259..20699, capped at the harness t1 for the
day type), 5 fixed seeds, rejection sampling so the count matches. Priced through arena.run_day exactly as the idea.
One pass over the days, both day types."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\regime"
GEN = r"D:\ApexOptions\data\research\14nov\agents\regime\gen_hmm_fadecalm.py"
gen = arena.load_gen(GEN)
SEEDS = [11, 23, 37, 41, 53]
LO, HI = 60 * 20 + 59, 60 * 344 + 59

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


def null_day(ctx, sides, rng, hi, tries=80):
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


t0 = time.time()
miss = {s: 0 for s in SEEDS}; need = 0
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        assert all(int(s[0]) % 60 == 59 for s in sig)
        idea = arena.run_day(ctx, sig)
        add("idea", idea, sp)
        for dl in (30, 120):
            add(f"delay{dl}", arena.run_day(ctx, [(int(s[0]) + dl, s[1], s[2]) for s in sig]), sp)
        add("flip", arena.run_day(ctx, [(int(s[0]), "PE" if s[1] == "CE" else "CE", s[2]) for s in sig]), sp)
        if idea:
            sides = [t["side"] for t in idea]
            hi = min(HI, arena.EXP["t1"] if ctx["D"]["dte0"] else arena.NORM["t1"])
            need += len(idea)
            for s in SEEDS:
                rng = np.random.default_rng(s * 100003 + int(d.replace("-", "")))
                got = null_day(ctx, sides, rng, hi)
                miss[s] += len(idea) - len(got)
                add(f"null_{s}", got, sp)
        _PC.clear()
    print(sp, "done", f"{time.time() - t0:.0f}s", flush=True)
print("null trades needed", need, "missed per seed", miss)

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
print(R[["variant", "split", "days_type", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain", "pe_share"]].to_string(index=False))
print(f"{time.time() - t0:.0f}s")
