"""skeptic of F3 (gen_hmm_switch60): shared set-up for every s60_* script.

* one frozen data snapshot across processes: the option-history download (hist_wx) is still running, so has_wx(day)
  answers from the files whose write time is <= a cutoff (s60_cutoff.txt, written once by the first script, or the
  claim-era cutoff 15:42:00 when snap == "claim", the time the claimant's judged/window run read the folder);
* ctx["M"] (minute features) and ctx["X"] (per-second features) are not built: the generator reads neither (it reads
  ctx["D"]["fs"], ctx["D"]["dte0"] and ctx["meta"]["em"] only), and building M would WRITE shared feature files;
* option prices cached per (day, strike, side, mode) so the many null runs price each contract once.
Nothing here changes how a trade is priced or exited."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, glob, time, datetime as dt
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

V = r"D:\ApexOptions\data\research\14nov\agents\_verify\regime"
GEN = r"D:\ApexOptions\data\research\14nov\agents\regime\gen_hmm_switch60.py"
CUT = os.path.join(V, "s60_cutoff.txt")
CLAIM_CUT = dt.datetime(2026, 11, 14, 15, 42, 0).timestamp()


def freeze(snap="cur"):
    if snap == "claim":
        cut = CLAIM_CUT
    else:
        if not os.path.exists(CUT):
            open(CUT, "w").write(repr(time.time()))
        cut = float(open(CUT).read())
    ok = {os.path.basename(p)[:10] for p in glob.glob(os.path.join(arena.WX, "*.parquet")) if os.path.getmtime(p) <= cut}
    ok |= {os.path.basename(p)[:10] for p in glob.glob(os.path.join(arena.WX2, "*.parquet")) if os.path.getmtime(p) <= cut}
    arena.has_wx = lambda day: day in ok
    arena._minute_feats = lambda day: None
    lab1s.feats_full = lambda D: {}
    orig = arena._price
    PC = {}

    def cached(D, K, side, mode):
        key = (D["day"], K, side, mode)
        if key not in PC:
            if len(PC) > 400:
                PC.clear()
            PC[key] = orig(D, K, side, mode)
        return PC[key]
    arena._price = cached
    return cut, ok


def ddays(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
