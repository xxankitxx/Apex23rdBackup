"""extra skeptic checks (one consistent data snapshot): (a) the idea again, (b) the HMM gate removed (fade EVERY first
10-minute 0.2-em stretch), (c) follow every stretch, (d) a TIME-OF-DAY-MATCHED null: the same count and sides per day
as the idea's executed trades, entry seconds drawn from the idea's own pooled entry seconds for that split and day type
plus a uniform +-300 s jitter (removes the time-of-day advantage a uniform null may hand the idea), 5 fixed seeds."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\regime")
import numpy as np, pandas as pd
import arena, lab1s
import regime_lib as RL
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\regime"
gen = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\regime\gen_hmm_fadecalm.py")
fade_all = RL.make([(10, 0.2, 1.01, 9.0, ("normal", "expiry"))])      # P(busy) < 1.01 always -> fade every stretch
follow_all = RL.make([(10, 0.2, -1.0, -0.5, ("normal", "expiry"))])   # P(busy) >= -0.5 always -> follow every stretch
SEEDS = [11, 23, 37, 41, 53]
LO, HI = 60 * 20 + 59, 60 * 344 + 59
I0 = pd.read_parquet(os.path.join(V, "tr_idea.parquet"))
I0["typ"] = np.where(I0.dte == 0, "expiry", "normal")
POOL = {(sp, t): (g.i_in.to_numpy() - 1) for (sp, t), g in I0.groupby(["split", "typ"])}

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


def tnull_day(ctx, sides, rng, pool, hi, tries=80):
    n = len(sides); best = []
    for _ in range(tries):
        ts = np.clip(rng.choice(pool, size=n) + rng.integers(-300, 301, size=n), LO, hi)
        sd = rng.permutation(np.array(sides))
        got = arena.run_day(ctx, [(int(a), str(b), "tnull") for a, b in sorted(zip(ts, sd))])
        if len(got) > len(best):
            best = got
        if len(got) == n:
            break
    return best


t0 = time.time(); miss = {s: 0 for s in SEEDS}
for sp in ("found", "judged"):
    for d in arena.sessions(sp):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        idea = arena.run_day(ctx, gen(ctx) or [])
        add("idea", idea, sp)
        add("fade_all", arena.run_day(ctx, fade_all(ctx) or []), sp)
        add("follow_all", arena.run_day(ctx, follow_all(ctx) or []), sp)
        if idea:
            sides = [t["side"] for t in idea]
            hi = min(HI, arena.EXP["t1"] if ctx["D"]["dte0"] else arena.NORM["t1"])
            for s in SEEDS:
                rng = np.random.default_rng(s * 7919 + int(d.replace("-", "")))
                got = tnull_day(ctx, sides, rng, POOL[(sp, typ)], hi)
                miss[s] += len(idea) - len(got)
                add(f"tnull_{s}", got, sp)
        _PC.clear()
    print(sp, "done", f"{time.time() - t0:.0f}s", flush=True)
print("missed per seed", miss)

res = []
for v, ts in out.items():
    T = pd.DataFrame(ts)
    T.to_parquet(os.path.join(V, f"tx_{v}.parquet"))
    for sp in ("found", "judged"):
        for typ in ("normal", "expiry"):
            days = ddays(sp, typ)
            Tt = T[T.day.isin(days) & (T.split == sp)] if len(T) else T
            res.append(dict(variant=v, split=sp, days_type=typ, **arena.stats(Tt, days)))
R = pd.DataFrame(res)
R.to_csv(os.path.join(V, "res_extra.csv"), index=False)
pd.set_option("display.width", 250)
print(R[["variant", "split", "days_type", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t"]].to_string(index=False))
tn = R[R.variant.str.startswith("tnull_")].groupby(["split", "days_type"])[["per_trade", "day_sum"]].agg(["mean", "std", "max"]).round(2)
print(tn.to_string())
print(f"{time.time() - t0:.0f}s")
