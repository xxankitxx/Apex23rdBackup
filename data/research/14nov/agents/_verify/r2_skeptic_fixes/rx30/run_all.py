"""skeptic re-check of reentry rx30: official evaluate, 30 s / 120 s delays, 5-seed random null, concentration."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\reentry\gen_rx30.py"
SEEDS = [11, 23, 37, 41, 59]
SPL = ("found", "judged", "window")
base_gen = arena.load_gen(GEN)
CACHE = {}
log = open(os.path.join(HERE, "run_all.log"), "a", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True); log.write(s + "\n"); log.flush()


def g_base(ctx):
    s = base_gen(ctx) or []
    CACHE[ctx["day"]] = list(s)
    return s


def shifted(dly):
    def g(ctx):
        s = CACHE.get(ctx["day"])
        if s is None:
            s = base_gen(ctx) or []
        return [(int(x[0]) + dly,) + tuple(x[1:]) for x in s]
    return g


t0 = time.time()
R = arena.evaluate(g_base, name="rx30", splits=SPL, day_types=("normal", "expiry"), save=os.path.join(HERE, "trades_base.parquet"))
R.to_csv(os.path.join(HERE, "R_base.csv"), index=False)
P("== base", round(time.time() - t0)); arena.report(R)
P(R.to_string())
json.dump({d: [list(map(lambda v: v if not isinstance(v, (np.integer,)) else int(v), x[:3])) for x in s] for d, s in CACHE.items()},
          open(os.path.join(HERE, "base_signals.json"), "w"))

for dly in (30, 120):
    t0 = time.time()
    Rd = arena.evaluate(shifted(dly), name=f"rx30_d{dly}", splits=SPL, day_types=("normal",), save=os.path.join(HERE, f"trades_d{dly}.parquet"))
    Rd.to_csv(os.path.join(HERE, f"R_d{dly}.csv"), index=False)
    P(f"== delay {dly}", round(time.time() - t0)); P(Rd.to_string())

TB = pd.read_parquet(os.path.join(HERE, "trades_base.parquet"))
sig_s = (TB.i_in - 1).to_numpy()
A, B = int(sig_s.min()), int(sig_s.max())
P("active window (signal seconds)", A, B, "minutes", A // 60, B // 60)
BYDAY = {d: list(g.sort_values("i_in").side) for d, g in TB.groupby("day")}
COOL = arena.NORM["cool"]


def null(seed):
    def g(ctx):
        d = ctx["day"]
        sides = BYDAY.get(d)
        if not sides or ctx["D"]["dte0"]:
            return []
        rng = np.random.default_rng([seed, int(d.replace("-", ""))])
        sides = list(rng.permutation(sides))
        n = len(sides)
        secs = sorted(int(x) for x in rng.integers(A, B + 1, n))
        out = []; free = arena.NORM["t0"]
        for k in range(n):
            s = secs[k]
            if s < free:
                s = free + int(rng.integers(0, 301))
            if s > B:
                if free > B:
                    break
                s = int(rng.integers(free, B + 1))
            for tr in range(4):
                T = arena.run_day(ctx, [(s, sides[k], "null")])
                if T:
                    break
                s += 60
            if not T:
                continue
            out.append((s, sides[k], "null"))
            free = T[0]["i_out"] + COOL
        return out
    return g


for sd in SEEDS:
    t0 = time.time()
    Rn = arena.evaluate(null(sd), name=f"null{sd}", splits=("found", "judged"), day_types=("normal",), pooled=False,
                        save=os.path.join(HERE, f"trades_null{sd}.parquet"))
    Rn.to_csv(os.path.join(HERE, f"R_null{sd}.csv"), index=False)
    P(f"== null seed {sd}", round(time.time() - t0)); P(Rn.to_string())
P("DONE")
