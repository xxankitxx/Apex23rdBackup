import os, sys
ROOT = r"D:\ApexOptions"; sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "best15dec"))
import numpy as np, akit as AK
from apex.engine import summit as SM
BK = AK.BK; D0 = BK.C.load(); SM._grid = lambda d: AK.tape(d); shown = 0; ST = {0: [0, 0, 0, 0], 1: [0, 0, 0, 0]}
for day in list(AK.K.DAYS) + AK.NEW:
    G = AK.tape(day); Ks = G["K"].astype(float)
    for t in D0[day]["books"].get("ts_c20_9y", []):
        f = BK.FE.get((day, "ts_c20_9y", round(float(t["t_in"]))))
        if not f or not np.isfinite(f["iv"]): continue
        trig = float(t.get("trigger_t") or t["t_in"]); exp = t["key"].split("|")[2]; out = []
        for off in (0, 1):
            i = int(round(trig - G["t_open"])) - off; rows = []
            for j, k in enumerate(Ks):
                for c, rr in ((0, "CE"), (1, "PE")):
                    b, a = float(G["opt"][i, j, c, 0]), float(G["opt"][i, j, c, 1])
                    if np.isfinite(b) and np.isfinite(a): rows.append({"key": f"{k}{rr}", "strike": k, "rr": rr, "expiry": exp, "bid": b, "ask": a, "age": 0.0})
            cp = {}; [cp.setdefault(r["strike"], {}).__setitem__(r["rr"], 0.5 * (r["bid"] + r["ask"])) for r in rows]
            F = SM.parity_forward([(k, v["CE"], v["PE"]) for k, v in cp.items() if len(v) == 2])
            out.append((SM.chain_iv(rows, f"{float(t['strike'])}{t['rr']}", trig - off), F, float(G["fwd"][i]), len(rows)))
        for off in (0, 1):
            v = out[off][0]; ST[off][0] += 1; ST[off][1] += v is None; ST[off][2] += v is not None and abs(v - f['iv']) > 0.05; ST[off][3] += v is not None and (v < 15) != (f['iv'] < 15)
        if abs(out[1][0] - f["iv"]) > 0.3 and shown < 6:
            shown += 1; print(day, exp, t["rr"], t["strike"], "study %.2f" % f["iv"], "offline %.2f" % SM.offline_iv(day, t["strike"], t["rr"], trig), "| now: iv %.2f F %.2f gridF %.2f rows %d | 1s before: iv %.2f F %.2f gridF %.2f rows %d" % (out[0] + out[1]), "T min %.1f" % ((SM.expiry_epoch(exp) - trig) / 60))

print('signals, missing, gap over 0.05, other side of 15: at the signal second', ST[0], '| one second before', ST[1])
