"""15 Dec: the LIVE volatility reading (apex.engine.summit.chain_iv on one second's chain rows) against the study's
reading, for every Leader signal of the 38 recorded days; and the time one live admission takes. Read-only."""
import os, sys, time, json
ROOT = r"D:\ApexOptions"; sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "best15dec"))
import numpy as np
import akit as AK
from apex.engine import summit as SM
BK = AK.BK; DAYS = list(AK.K.DAYS) + AK.NEW
D0 = BK.C.load(); n = same = flips = none = 0; worst = 0.0; rows_n = []; DF = {0: [], 1: []}; OFF = int(sys.argv[1]) if len(sys.argv) > 1 else 0
for day in DAYS:
    G = AK.tape(day); Ks = G["K"].astype(float); exp = str(G.get("expiry") or G.get("exp") or day)
    for t in D0[day]["books"].get("ts_c20_9y", []):
        f = BK.FE.get((day, "ts_c20_9y", round(float(t["t_in"]))))
        if not f or not np.isfinite(f["iv"]): continue
        trig = float(t.get("trigger_t") or t["t_in"]); i = int(round(trig - G["t_open"])) - OFF
        if i < 1 or i >= len(G["opt"]): continue
        rows = []
        for j, k in enumerate(Ks):
            for c, rr in ((0, "CE"), (1, "PE")):
                b, a = float(G["opt"][i, j, c, 0]), float(G["opt"][i, j, c, 1])
                if np.isfinite(b) and np.isfinite(a):
                    rows.append({"key": f"NIFTY|OPT|{t['key'].split('|')[2]}|{int(k)}|{rr}", "strike": k, "rr": rr, "expiry": t["key"].split("|")[2], "bid": b, "ask": a, "age": 0.0})
        rows_n.append(len(rows))
        key = f"NIFTY|OPT|{t['key'].split('|')[2]}|{int(float(t['strike']))}|{t['rr']}"
        iv = SM.chain_iv(rows, key, trig); n += 1
        if iv is None: none += 1; continue
        DF[int(t['key'].split('|')[2] == day)].append(iv - f['iv'])
        worst = max(worst, abs(iv - f["iv"])); same += abs(iv - f["iv"]) < 0.25; flips += (iv < 15.0) != (f["iv"] < 15.0)
print(f"Leader signals {n}: live reading missing {none}; within 0.25 vol points {same}; largest gap {worst:.2f}; on the other side of the 15.0 line {flips}; chain rows per second about {int(np.median(rows_n))}")

for e in (0, 1):
    d = np.array(DF[e]); print("expiry day" if e else "other days", len(d), "median gap %.3f" % np.median(np.abs(d)), "mean signed %.3f" % d.mean(), "over 1 point:", int((np.abs(d) > 1).sum()), "exact:", int((np.abs(d) < 0.01).sum()))
