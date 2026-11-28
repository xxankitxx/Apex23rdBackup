"""extra skeptic checks (found, judged, window; normal days):
  flip   the SAME signal seconds, the OTHER side (i.e. follow the break), same XE ladder: does the side matter?
  jit_s  the same side, each signal moved by a random 5-30 min (random sign): does the break moment matter, with
         time of day roughly kept (3 seeds)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\r2_xfade_two_sided\gen_xfade_gauge.py"
gen = arena.load_gen(GEN)
t00 = time.time()
JS = [5, 17, 29]


def norm_days(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


OUT = {}
for si, sp in enumerate(("found", "judged", "window")):
    days = norm_days(sp)
    acc = {"flip": [], **{f"jit{s}": [] for s in JS}}
    rngs = {s: np.random.default_rng([s, si]) for s in JS}
    for d in days:
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        fl = [(int(s[0]), "PE" if s[1] == "CE" else "CE", s[2]) + tuple(s[3:]) for s in sig]
        T = arena.run_day(ctx, fl)
        for t in T:
            t.update(day=d)
        acc["flip"] += T
        for s in JS:
            r = rngs[s]
            js = [(int(x[0]) + int(r.choice([-1, 1]) * r.integers(300, 1801)),) + tuple(x[1:]) for x in sig]
            T = arena.run_day(ctx, js)
            for t in T:
                t.update(day=d)
            acc[f"jit{s}"] += T
    res = {}
    for k, L in acc.items():
        T = pd.DataFrame(L)
        st = arena.stats(T if len(T) else None, days)
        res[k] = {x: st[x] for x in ("trades", "per_day", "winners", "per_trade", "day_sum", "t") if x in st}
    OUT[sp] = res
    print(f"[{time.time() - t00:6.0f}s]", sp, json.dumps(res), flush=True)
json.dump(OUT, open(os.path.join(HERE, "verify2.json"), "w"), indent=1)
print("done", flush=True)
