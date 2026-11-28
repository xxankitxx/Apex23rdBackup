"""Empirical look-ahead test for gen_xfade: prefix invariance. For sample days, for every signal second c, rebuild the
context with the forward (fwd, fs) blanked AFTER c (X recomputed from the truncated forward with lab1s.feats_full)
and check that the signals at seconds <= c are exactly the full-data signals at seconds <= c. Any mismatch = the rule
read data after its decision second. Read-only."""
import os, sys, json, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
_orig_mf = arena._minute_feats
arena._minute_feats = lambda day: _orig_mf(day) if os.path.exists(os.path.join(arena.FE, f"{day}.parquet")) else None
gen = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\squeeze\gen_xfade.py")

days = []
for sp in ("found", "judged", "window"):
    ds = [d for d in arena.sessions(sp) if not arena.is_expiry(d)]
    rng = np.random.default_rng(7)
    days += list(rng.choice(ds, 4, replace=False))
res = []; bad = 0; checks = 0
t0 = time.time()
for d in days:
    ctx = arena.context(d)
    full = sorted((int(s[0]), s[1], s[2]) for s in gen(ctx))
    cuts = sorted({s[0] for s in full})
    for c in cuts:
        D2 = FL.Day(dict(ctx["D"]))
        fw = np.array(ctx["D"]["fwd"], float).copy(); fw[c + 1:] = np.nan
        fs = np.array(ctx["D"]["fs"], float).copy(); fs[c + 1:] = np.nan
        D2["fwd"] = fw; D2["fs"] = fs
        ctx2 = dict(ctx, D=D2, X=lab1s.feats_full(D2))
        part = sorted((int(s[0]), s[1], s[2]) for s in gen(ctx2))
        a = [s for s in full if s[0] <= c]; b = [s for s in part if s[0] <= c]
        checks += 1
        if a != b:
            bad += 1
            res.append(dict(day=d, cut=c, full=a[-3:], trunc=b[-3:]))
    print(d, len(full), "signals", round(time.time() - t0), "s", flush=True)
print("checks", checks, "mismatches", bad)
json.dump(dict(days=[str(x) for x in days], checks=checks, mismatches=bad, examples=res[:10]), open(os.path.join(HERE, "x3_prefix.json"), "w"), indent=1, default=str)
