"""empirical causality check: for every signal second k of gen_fb_or15slow, freeze the smoothed forward (and the
forward) after k at its value at k, re-run the generator, and require the signals at seconds <= k to be identical.
Also a second variant overwrites everything after k with noise. Writes only into this folder."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import arena, lab1s
from apex import fastlab as FL

arena._minute_feats = lambda day: None
GEN = r"D:\ApexOptions\data\research\14nov\agents\failed_brk\gen_fb_or15slow.py"
gen = arena.load_gen(GEN)
sys.path.insert(0, HERE)
from verify import exp_days

log = open(os.path.join(HERE, "trunc.log"), "w", encoding="utf-8")
n_sig = n_bad = 0
rng = np.random.default_rng(7)
for sp in ("found", "judged", "window"):
    for d in exp_days(sp):
        ctx = arena.context(d)
        if ctx is None:
            continue
        D = ctx["D"]
        sig = gen(ctx) or []
        for s in sig:
            k = int(s[0])
            for how in ("freeze", "noise"):
                D2 = FL.Day(dict(D))
                fs = np.asarray(D["fs"], float).copy(); fw = np.asarray(D["fwd"], float).copy()
                if how == "freeze":
                    fs[k + 1:] = fs[k]; fw[k + 1:] = fw[k]
                else:
                    z = np.cumsum(rng.normal(0, 3.0, len(fs) - k - 1))
                    fs[k + 1:] = fs[k] + z; fw[k + 1:] = fw[k] + z
                D2["fs"] = fs; D2["fwd"] = fw
                ctx2 = dict(ctx, D=D2)
                s2 = gen(ctx2) or []
                a = [(x[0], x[1]) for x in sig if x[0] <= k]
                b = [(x[0], x[1]) for x in s2 if x[0] <= k]
                ok = a == b
                n_sig += 1; n_bad += (not ok)
                if not ok:
                    print(f"MISMATCH {d} k={k} {how} orig={a} trunc={b}", file=log, flush=True)
        print(f"{sp} {d} sig={len(sig)}", file=log, flush=True)
print(f"DONE checks={n_sig} mismatches={n_bad}", file=log, flush=True)
