"""skeptic pass on the auditor's orbfade reference: idea, delay 30/120 s, side flip, random-entry nulls (same count
and side per day, random second inside the idea's active window 900..19499), one day-major pass.
Read-only on shared files; writes only into this folder."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "gen_orbfade.py")
SEEDS = [11, 23, 37, 41, 53] + [101 + 7 * k for k in range(15)]     # first five are the primary null list
LO, HI = 900, 325 * 60 - 1                                            # orbfade scans 900 .. 19499
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 9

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


def null_day(ctx, sides, rng):
    n = len(sides); keep = {}; best = []
    for it in range(15):
        sig = []
        for k, side in enumerate(sides):
            t = keep[k] if k in keep else int(rng.integers(LO, HI + 1))
            sig.append((t, side, f"null:{k}"))
        T = arena.run_day(ctx, sig)
        keep = {int(t["tag"].split(":")[1]): t["i_in"] - 1 for t in T}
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
    keys = ["idea", "d30", "d120", "flip"] + [f"n{s}" for s in SEEDS]
    out = {k: [] for k in keys}
    elig = []; t0 = time.time()
    log = open(os.path.join(HERE, "v1_main.log"), "w")
    for n_, d in enumerate(sorted(days_by)):
        if n_ >= LIMIT:
            break
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        if d not in lab1s.meta() or not (d in arena.REC or os.path.exists(arena._fut_path(d))):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        elig.append((d, days_by[d], typ))
        sig = g(ctx) or []
        runs = {"idea": sig,
                "d30": [(int(s[0]) + 30,) + tuple(s[1:]) for s in sig],
                "d120": [(int(s[0]) + 120,) + tuple(s[1:]) for s in sig],
                "flip": [(s[0], "CE" if s[1] == "PE" else "PE", "flip") for s in sig]}
        T0 = None
        for key, ss in runs.items():
            Tx = arena.run_day(ctx, ss)
            for t in Tx:
                t["split"] = days_by[d]; t["typ"] = typ; t["sig_i"] = int(ss[0][0]) if ss else -1
            out[key] += Tx
            if key == "idea":
                T0 = Tx
        if T0:
            sides = [t["side"] for t in T0]
            for s in SEEDS:
                rng = np.random.default_rng([s, int(d.replace("-", ""))])
                Tn = null_day(ctx, sides, rng)
                for t in Tn:
                    t["split"] = days_by[d]; t["typ"] = typ; t["n_target"] = len(sides)
                out[f"n{s}"] += Tn
        log.write(f"{n_} {d} {days_by[d]} {typ} sig={sig[:1]} idea={len(T0)} {time.time() - t0:.0f}s\n"); log.flush()
    pd.DataFrame(elig, columns=["day", "split", "typ"]).to_csv(os.path.join(HERE, "v1_days.csv"), index=False)
    for k, v in out.items():
        pd.DataFrame(v).to_parquet(os.path.join(HERE, f"v1_tr_{k}.parquet"))
    log.write(f"DONE {time.time() - t0:.0f}s\n"); log.close()


if __name__ == "__main__":
    main()
