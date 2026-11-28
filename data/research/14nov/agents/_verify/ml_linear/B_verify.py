"""skeptic checks of ml_B (frozen mirrored ridge, 10:00-11:30 block only, features gap + tod, q 0.05).
  part 1  arena.evaluate on found / judged / window, both day types (the claim's own numbers)
  part 2  one pass over the same sessions:
          idea      (must equal part 1)
          delay30 / delay120   every signal second shifted later
          flip      same seconds, opposite side
          nullT_s   per day the SAME count and side multiset as the idea's executed trades, uniform random decision
                    seconds inside the idea's active hours (2759 .. 8099 = minutes 45..134, second 59), 5 fixed seeds
          nullD_s   (day-selection null, extra) the same total trades and side mix moved to RANDOM normal days of the
                    same split, random seconds in the same hours, 5 fixed seeds
Nulls draw with rejection sampling (up to TRIES) for an exact count, then a fill step. Priced through arena.run_day.
Only existing minute-feature files are read (ml_B never reads ctx["M"]); nothing shared is written."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

V = r"D:\ApexOptions\data\research\14nov\agents\_verify\ml_linear"
GEN = r"D:\ApexOptions\data\research\14nov\agents\ml_linear\gen_B.py"
SEEDS = [11, 23, 37, 41, 53]
LO, HI = 45 * 60 + 59, 134 * 60 + 59
TRIES = 150

# never build a shared minute-feature file: read it if it is there, else None (ml_B does not use ctx["M"])
_orig_mf = arena._minute_feats
def _mf_readonly(day):
    if not os.path.exists(os.path.join(arena.FE, f"{day}.parquet")):
        return None
    return _orig_mf(day)
arena._minute_feats = _mf_readonly

t0 = time.time()
PART = sys.argv[1] if len(sys.argv) > 1 else "all"

if PART in ("all", "1"):
    R = arena.evaluate(GEN, name="ml_B_verify", splits=("found", "judged", "window"), save=os.path.join(V, "B_tr_repro.parquet"))
    arena.report(R)
    R.to_csv(os.path.join(V, "B_res_repro.csv"), index=False)
    print(f"part1 {time.time() - t0:.0f}s", flush=True)

if PART in ("all", "2"):
    gen = arena.load_gen(GEN)
    _orig_price = arena._price
    _PC = {}
    def _cached_price(D, K, side, mode):
        key = (D["day"], K, side, mode)
        if key not in _PC:
            _PC[key] = _orig_price(D, K, side, mode)
        return _PC[key]
    arena._price = _cached_price

    def ddays(sp, typ="normal"):
        return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
                and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]

    out = {}
    def add(v, ts, sp):
        for t in ts:
            t["split"] = sp
        out.setdefault(v, []).extend(ts)

    def null_day(ctx, sides, rng):
        n = len(sides); best = []
        for _ in range(TRIES):
            s = sorted([(int(rng.integers(LO, HI + 1)), sd, "null") for sd in sides], key=lambda x: x[0])
            got = arena.run_day(ctx, s)
            if len(got) > len(best):
                best = got
            if len(got) == n:
                return best, 0
        missing = list(sides)
        for t in best:
            missing.remove(t["side"])
        for sd in missing:
            for _ in range(200):
                cand = sorted([(int(t["i_in"]) - 1, t["side"], "null") for t in best] + [(int(rng.integers(LO, HI + 1)), sd, "null")],
                              key=lambda x: x[0])
                got = arena.run_day(ctx, cand)
                if len(got) == len(best) + 1:
                    best = got; break
        return best, n - len(best)

    need = 0; miss = {}; idea_days = {}
    expiry_sig = 0
    for sp in ("found", "judged", "window"):
        for d in arena.sessions(sp):
            typ = "expiry" if arena.is_expiry(d) else "normal"
            if typ == "expiry" and not arena.has_wx(d):
                continue
            ctx = arena.context(d)
            if ctx is None:
                continue
            sig = gen(ctx) or []
            if typ == "expiry":
                expiry_sig += len(sig)
                continue
            idea = arena.run_day(ctx, sig)
            add("idea", idea, sp)
            for dl in (30, 120):
                add(f"delay{dl}", arena.run_day(ctx, [(int(s[0]) + dl, s[1], s[2]) for s in sig]), sp)
            add("flip", arena.run_day(ctx, [(int(s[0]), "PE" if s[1] == "CE" else "CE", s[2]) for s in sig]), sp)
            if idea:
                need += len(idea)
                idea_days.setdefault(sp, []).append((d, [t["side"] for t in idea]))
                sides = [t["side"] for t in idea]
                for s in SEEDS:
                    got, m = null_day(ctx, sides, np.random.default_rng(s * 100003 + int(d.replace("-", ""))))
                    miss[f"nullT_{s}"] = miss.get(f"nullT_{s}", 0) + m
                    add(f"nullT_{s}", got, sp)
            _PC.clear()
        print(sp, "pass done", f"{time.time() - t0:.0f}s", flush=True)
    print("signals on expiry days:", expiry_sig, flush=True)

    # day-selection null: the idea's (count, sides) blocks moved to random normal days of the same split
    for sp, lst in idea_days.items():
        pool_days = ddays(sp)
        for s in SEEDS:
            rng = np.random.default_rng(s * 7919 + {"found": 1, "judged": 2, "window": 3}[sp])
            pick = rng.choice(len(pool_days), size=len(lst), replace=False)
            for (d0, sides), j in zip(lst, pick):
                d = pool_days[int(j)]
                ctx = arena.context(d)
                if ctx is None:
                    continue
                got, m = null_day(ctx, sides, rng)
                miss[f"nullD_{s}"] = miss.get(f"nullD_{s}", 0) + m
                add(f"nullD_{s}", got, sp)
                _PC.clear()
        print(sp, "nullD done", f"{time.time() - t0:.0f}s", flush=True)
    print("null trades needed", need, "missed", miss, flush=True)
    json.dump(dict(need=need, miss=miss, idea_days=idea_days), open(os.path.join(V, "B_miss.json"), "w"))

    C = arena.champion_trades()
    res = []
    for v, ts in out.items():
        T = pd.DataFrame(ts)
        T.to_parquet(os.path.join(V, f"B_tr_{v}.parquet"))
        for sp in ("found", "judged", "window"):
            days = ddays(sp)
            Tt = T[T.day.isin(days) & (T.split == sp)] if len(T) else T
            st = arena.stats(Tt, days)
            Ct = C[C.day.isin(days)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            st["pooled_gain"] = round(arena.stats(both, days).get("day_sum", 0) - arena.stats(Ct, days).get("day_sum", 0), 1)
            if len(Tt):
                st["pe_share"] = round(100 * (Tt.side == "PE").mean(), 1)
                st["median"] = round(float(Tt.ret.median()), 2)
            res.append(dict(variant=v, split=sp, **st))
    R = pd.DataFrame(res)
    R.to_csv(os.path.join(V, "B_res_tests.csv"), index=False)
    pd.set_option("display.width", 250)
    cols = ["variant", "split", "sessions", "trades", "per_day", "winners", "per_trade", "median", "day_sum", "t", "pooled_gain", "pe_share"]
    print(R[[c for c in cols if c in R]].to_string(index=False))
    print(f"part2 {time.time() - t0:.0f}s", flush=True)
