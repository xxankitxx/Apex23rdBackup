"""scalp p1: cache the FOUND split's per-second forward (fs, fwd) and per-minute M once, for fast screening.
Found split only (7 May - 16 Oct 2026). Nothing from judged / window / holdout is read."""
import sys, time, os, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, lab1s
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
days = [d for d in arena.sessions("found") if d in lab1s.meta() and (not arena.is_expiry(d) or arena.has_wx(d))]
FS, FW, info, Ms = [], [], [], []
t0 = time.time()
for d in days:
    ctx = arena.context(d)
    if ctx is None:
        continue
    D = ctx["D"]
    FS.append(np.asarray(D["fs"], np.float64)); FW.append(np.asarray(D["fwd"], np.float64))
    info.append(dict(day=d, dte=int(D["dte"]), dte0=bool(D["dte0"]), iv=float(D["iv"]), em=float(ctx["meta"]["em"] or np.nan),
                     rv20=float(ctx["meta"]["rv20"] or np.nan), gap=float(ctx["meta"]["gap"] or 0), pc=ctx["meta"]["pc"],
                     ph=ctx["meta"]["ph"], pl=ctx["meta"]["pl"], T0=float(D["T"][0]), hasM=ctx["M"] is not None))
    if ctx["M"] is not None:
        Ms.append(ctx["M"].assign(day=d))
np.savez_compressed(os.path.join(HERE, "cache_found.npz"), fs=np.array(FS), fwd=np.array(FW))
pd.DataFrame(info).to_csv(os.path.join(HERE, "cache_found_info.csv"), index=False)
if Ms:
    pd.concat(Ms, ignore_index=True).to_parquet(os.path.join(HERE, "cache_found_M.parquet"))
print(len(info), "days", round(time.time() - t0), "s")
