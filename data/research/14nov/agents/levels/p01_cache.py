"""levels 01: cache the FOUND split's per-second smoothed forward and the causal levels (no option pricing)."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, json
import arena, lab1s
from apex import fastlab as FL
import lv_lib
t0 = time.time()
days = arena.sessions("found")
FS, keep, info = [], [], []
for d in days:
    D = lab1s.session(d, fwd=FL.load_day(d)["fwd"].copy()) if d in arena.REC else lab1s.session(d)
    if D is None:
        continue
    expd = bool(D["dte0"])
    if expd and not arena.has_wx(d):
        continue
    L = lv_lib.levels(d, D["fs"], rec=d in arena.REC)
    if L is None:
        continue
    keep.append(d); FS.append(D["fs"].astype(np.float32))
    info.append(dict(day=d, dte=int(D["dte"]), expd=expd, iv=float(D["iv"]), wx=bool(arena.has_wx(d)), rec=d in arena.REC, **L))
np.save(os.path.join(HERE, "cache_fs_found.npy"), np.array(FS))
json.dump(info, open(os.path.join(HERE, "cache_info_found.json"), "w"))
print(len(keep), "sessions;", sum(x["expd"] for x in info), "expiry;", "%.0f s" % (time.time() - t0))
import pandas as pd
I = pd.DataFrame(info)
I["gap"] = I.open - I.pdc; I["gap_em"] = I.gap / I.em
I["pr_em"] = (I.pdh - I.pdl) / I.em
print(I[["off", "gap", "gap_em", "pr_em", "em"]].describe().round(2))
print(I[I.rec][["day", "off"]])
