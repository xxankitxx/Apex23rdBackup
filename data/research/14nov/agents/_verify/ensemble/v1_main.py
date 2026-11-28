"""skeptic pass on the ensemble G1 claim: reproduce, delay 30/120 s, random-entry nulls (5 seeds), one day-major pass.
Read-only on shared files; writes only into this folder."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\ensemble")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
import fams

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\ensemble\gen_G1.py"
SEEDS = [11, 23, 37, 41, 53]
WIN = {"normal": (659, 20700), "expiry": (359, 19500)}     # union of the units' own windows, clipped to the harness t0/t1
JIT = 1800                                                 # null B: +-30 min around the idea's own entry, same side/exit

# price cache across run_day calls (same numbers, fewer recomputations)
_PC = {}
_orig_price = arena._price


def _price_cached(D, K, side, mode):
    key = (D["day"], float(K), side, mode)
    if key not in _PC:
        if len(_PC) > 400:
            _PC.clear()
        _PC[key] = _orig_price(D, K, side, mode)
    return _PC[key]


arena._price = _price_cached


def exits_of(tag):
    x = tag.split(":")[2]
    return dict(fams.EXITS[x])


def null_day(ctx, pairs, lo, hi, rng, base=None):
    """pairs: [(side, exits)], n = len(pairs). Random entry seconds in [lo, hi] (or base[k] +- JIT), iterated so the
    executed count matches n where it can. Returns the trades."""
    n = len(pairs)
    keep = {}                      # k -> second (executed signals keep their time)
    T = []
    best = []
    for it in range(15):
        sig = []
        for k, (side, ex) in enumerate(pairs):
            if k in keep:
                t = keep[k]
            elif base is None:
                t = int(rng.integers(lo, hi + 1))
            else:
                t = int(np.clip(base[k] + rng.integers(-JIT, JIT + 1), lo, hi))
            sig.append((t, side, f"null:{k}", ex))
        T = arena.run_day(ctx, sig)
        done = {int(t["tag"].split(":")[1]): t["i_in"] - 1 for t in T}
        keep = done
        if len(T) > len(best) or not best:
            best = T
        if len(T) >= n:
            break
    return best


def main():
    g = arena.load_gen(GEN)
    days_by = {}
    for sp in ("found", "judged", "window"):
        for d in arena.sessions(sp):
            days_by[d] = sp
    out = {k: [] for k in ["idea", "d30", "d120"] + [f"nA{s}" for s in SEEDS] + [f"nB{s}" for s in SEEDS]}
    elig = []
    t0 = time.time()
    log = open(os.path.join(HERE, "v1_main.log"), "w")
    for n_, d in enumerate(sorted(days_by)):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        if d not in lab1s.meta():
            continue
        if not (d in arena.REC or os.path.exists(arena._fut_path(d))):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        elig.append((d, days_by[d], typ))
        sig = g(ctx) or []
        T0 = arena.run_day(ctx, sig)
        for t in T0:
            t["split"] = days_by[d]
        out["idea"] += T0
        for L, key in ((30, "d30"), (120, "d120")):
            s2 = [(int(s[0]) + L,) + tuple(s[1:]) for s in sig]
            Tx = arena.run_day(ctx, s2)
            for t in Tx:
                t["split"] = days_by[d]
            out[key] += Tx
        if T0:
            pairs = [(t["side"], exits_of(t["tag"])) for t in T0]
            base = [t["i_in"] - 1 for t in T0]
            lo, hi = WIN[typ]
            for s in SEEDS:
                rng = np.random.default_rng([s, int(d.replace("-", ""))])
                for nm, b in (("nA", None), ("nB", base)):
                    Tn = null_day(ctx, pairs, lo, hi, rng, b)
                    for t in Tn:
                        t["split"] = days_by[d]; t["n_target"] = len(pairs)
                    out[f"{nm}{s}"] += Tn
        log.write(f"{n_} {d} {days_by[d]} {typ} sig={len(sig)} idea={len(T0)} {time.time() - t0:.0f}s\n"); log.flush()
    pd.DataFrame(elig, columns=["day", "split", "typ"]).to_csv(os.path.join(HERE, "v1_days.csv"), index=False)
    for k, v in out.items():
        pd.DataFrame(v).to_parquet(os.path.join(HERE, f"v1_tr_{k}.parquet"))
    log.write(f"DONE {time.time() - t0:.0f}s\n"); log.close()


if __name__ == "__main__":
    main()
