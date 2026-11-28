"""meanrev 00: cache the found split's per-second forward (fs, fwd) and day facts in this folder, so event studies on the
underlying (no option pricing) are instant. Found split ONLY (7 May - 16 Oct 2026)."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import arena, lab1s
from apex import fastlab as FL

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache_found.npz")
days = arena.sessions("found")
FS, FW, IV, DTE, EM, EXPD, OK = [], [], [], [], [], [], []
keep = []
for d in days:
    D = lab1s.session(d, fwd=FL.load_day(d)["fwd"].copy()) if d in arena.REC else lab1s.session(d)
    if D is None:
        continue
    m = lab1s.meta()[d]
    expd = bool(D["dte0"])
    if expd and not arena.has_wx(d):
        continue
    keep.append(d)
    FS.append(D["fs"].astype(np.float32)); FW.append(D["fwd"].astype(np.float32))
    IV.append(D["iv"]); DTE.append(D["dte"]); EM.append(m.get("em") or np.nan); EXPD.append(expd); OK.append(arena.has_wx(d))
np.savez(OUT, days=np.array(keep), fs=np.array(FS), fwd=np.array(FW), iv=np.array(IV), dte=np.array(DTE), em=np.array(EM, float),
         expd=np.array(EXPD), wx=np.array(OK))
print(len(keep), "sessions cached;", sum(EXPD), "expiry")
