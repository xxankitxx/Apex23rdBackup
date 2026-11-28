"""Cache the FOUND split only (tuning data) for fast event studies: per-second smoothed forward, day facts, and the
real 1-minute option closes of every strike on file. Never touches judged / window / holdout."""
import sys, pickle, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
from s44_wxfeat import minute_grid

OUT = r"D:\ApexOptions\data\research\14nov\agents\dte\found_cache.pkl"
MCOLS = ["i", "o_iv", "o_skew", "o_wall_call", "o_wall_call_dist", "o_wall_put", "o_wall_put_dist", "o_pcr", "o_iv_rich",
         "o_oi_call15", "o_oi_put15", "f_vwap_d", "hw_mv15", "hw_brd15", "o_vol_pace"]

days = arena.sessions("found")
out = {}
t0 = time.time()
for d in days:
    ctx = arena.context(d)
    if ctx is None:
        continue
    D = ctx["D"]
    wx = arena._wx(d)
    opt = {}
    if wx is not None:
        for w in wx.what.unique():
            if w.startswith("opt:"):
                _, k, s = w.split(":")
                opt[(int(k), "CE" if s == "call" else "PE")] = minute_grid(wx, w).astype(np.float32)
    M = ctx["M"]
    out[d] = dict(fs=D["fs"].astype(np.float32), fwd=D["fwd"].astype(np.float32), T0=float(D["T"][0]), iv=float(D["iv"]),
                  dte=int(D["dte"]), dte0=bool(D["dte0"]), expiry=D["expiry"], meta=ctx["meta"], opt=opt,
                  M=None if M is None else M[[c for c in MCOLS if c in M.columns]].copy())
    print(d, D["dte"], len(opt), round(time.time() - t0, 1), flush=True)
pickle.dump(out, open(OUT, "wb"))
print("saved", len(out))
