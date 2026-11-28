"""unbiased random-entry null for F1: for every idea trade one random-second trade with the same side and the same
family exits, placed independently (no overlap rejection, so no selection on trade length), uniform in the idea's
active hours; day result = the compounded product of that day's n random trades. 5 seeds."""
import os, sys, pickle, time
OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\r2_signal_handover"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_signal_handover")
import numpy as np, pandas as pd
import arena, hand as H

STORE = pickle.load(open(os.path.join(OUT, "store.pkl"), "rb"))
XF = {"sl": 0.10, "trail": 25.0, "hold": 1200}
WIN = {"normal": (300, 20700), "expiry": (150, 19500)}
SEEDS = [11, 23, 37, 41, 53]
res = {}
T0 = time.time()
for k, (day, r) in enumerate(sorted(STORE.items())):
    if not r["idea"]:
        continue
    ctx = arena.context(day)
    pr = H.Pricer(ctx)
    lo, hi = WIN[r["typ"]]; lo = max(lo, pr.base["t0"]); hi = min(hi, pr.base["t1"])
    pairs = []
    for t in r["idea"]:
        fam = str(t["tag"]).split(":")[0]
        pairs.append((t["side"], dict(XF) if fam == "xfade" else {}))
    out = {}
    for sd in SEEDS:
        rng = np.random.default_rng(sd * 7919 + int(day.replace("-", "")) % 104729)
        rets = []
        for side, ex in pairs:
            for _ in range(200):
                s = int(rng.integers(lo, hi + 1))
                tt = pr.trade(s, side, ex)
                if tt is not None:
                    rets.append(tt["ret"]); break
        out[sd] = rets
    res[day] = dict(typ=r["typ"], null=out)
    if k % 25 == 0:
        print(k, day, f"{time.time() - T0:.0f}s", flush=True)
pickle.dump(res, open(os.path.join(OUT, "null2.pkl"), "wb"))
print("done", f"{time.time() - T0:.0f}s")
