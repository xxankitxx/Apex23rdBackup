"""12 Dec: each account trade's bid, second by second, from its entry to the close (apex.fastlab's recorded second rows).
Reads out/joined.pkl; writes out/paths.pkl {index: dict(bid=array from the entry second, n_hold, fut=array)}."""
import os, pickle, sys
import numpy as np
sys.path.insert(0, r"D:\ApexOptions")
from apex import fastlab as FL
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
T = pickle.load(open(os.path.join(OUT, "joined.pkl"), "rb"))
P, bad, cache = {}, 0, {}
err = []
for i, t in enumerate(T):
    d = t["day"]
    if d not in cache:
        cache.clear(); cache[d] = FL.load_day(d)
    D = cache[d]
    k = float(t["key"].split("|")[3]); K = D["K"].astype(float)
    j = int(np.argmin(np.abs(K - k)))
    r0 = int(round(t["t_in"] - D["t_open"])); r1 = int(round(t["t_out"] - D["t_open"]))
    if abs(K[j] - k) > 0.5 or r0 < 0 or r1 >= FL.N:
        bad += 1; continue
    c = 0 if t["rr"] == "CE" else 1
    q = D["opt"][r0:, j, c].astype(float)
    bid = q[:, 0].copy(); ask = q[:, 1].copy()
    okk = np.isfinite(bid) & (bid > 0)
    if okk.sum() < 5:
        bad += 1; continue
    idx = np.where(okk, np.arange(len(bid)), 0); np.maximum.accumulate(idx, out=idx); bid = bid[idx]      # carry the last live bid
    if not okk[0]:
        bid[: int(np.argmax(okk))] = bid[int(np.argmax(okk))]
    fut = D["fwd"][r0:].astype(float)
    n = r1 - r0
    xr = float(t["x"].get("exit") or 0) or float(t["entry"]) * (1 + t["ret"] / 100)
    err.append(100 * (bid[min(n, len(bid) - 1)] - xr) / t["entry"])
    P[i] = dict(bid=bid.astype(np.float32), ask0=float(ask[0]) if np.isfinite(ask[0]) else None, n=n, fut=fut.astype(np.float32), sgn=1 if t["rr"] == "CE" else -1)
pickle.dump(P, open(os.path.join(OUT, "paths.pkl"), "wb"))
e = np.array(err)
print(len(P), "paths,", bad, "without; bid at the exit second against the recorded exit, % of entry: median", round(float(np.median(e)), 2), "p5", round(float(np.percentile(e, 5)), 2), "p95", round(float(np.percentile(e, 95)), 2), "abs>3:", int((np.abs(e) > 3).sum()))
