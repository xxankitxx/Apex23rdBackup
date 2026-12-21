"""15 Dec: the LIVE volatility reading (apex.engine.summit.chain_iv on one second's chain rows) against the study's
reading, for every Leader signal of the 38 recorded days; and the time one live admission takes. Read-only."""
import os, sys, time, json
ROOT = r"D:\ApexOptions"; sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "best15dec"))
import numpy as np
import akit as AK
from apex.engine import summit as SM
BK = AK.BK; DAYS = list(AK.K.DAYS) + AK.NEW
D0 = BK.C.load(); n = same = flips = none = 0; worst = 0.0; rows_n = []
for day in DAYS:
    G = AK.tape(day); Ks = G["K"].astype(float); exp = str(G.get("expiry") or G.get("exp") or day)
    for t in D0[day]["books"].get("ts_c20_9y", []):
        f = BK.FE.get((day, "ts_c20_9y", round(float(t["t_in"]))))
        if not f or not np.isfinite(f["iv"]): continue
        trig = float(t.get("trigger_t") or t["t_in"]); i = int(round(trig - G["t_open"]))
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
        worst = max(worst, abs(iv - f["iv"])); same += abs(iv - f["iv"]) < 0.25; flips += (iv < 15.0) != (f["iv"] < 15.0)
print(f"Leader signals {n}: live reading missing {none}; within 0.25 vol points {same}; largest gap {worst:.2f}; on the other side of the 15.0 line {flips}; chain rows per second about {int(np.median(rows_n))}")
# time of one live admission on a full-size step
rows = rows; by = {r["key"]: r for r in rows}
books = {b: type("B", (), {"trades": [{"rr": "CE" if q % 2 else "PE", "t_out": trig - 60 * q, "entry": 100.0, "exit": 101.0} for q in range(60)]})() for b in SM.CROWD_BOOKS}
tp = SM.offline_tape(DAYS[-1]); ctx = {"now_s": trig, "options": rows, "by_key": by, "summit_tape": tp}
xs = []
for bk in (SM.LEAD, SM.BRK, SM.PULL, SM.ORB, SM.FILL):
    for _ in range(200):
        a = time.perf_counter(); SM.refuse(bk, "CE", float(t["strike"]), trig, [], SM.LiveEnv(ctx, books, key, DAYS[-1], folder_=os.path.join(os.path.dirname(os.path.abspath(__file__)), "ranges"))); xs.append(1000 * (time.perf_counter() - a))
print(f"one admission: median {np.median(xs):.2f} ms, slowest {max(xs):.2f} ms (115 crowd books x 60 trades, {len(rows)} chain rows)")
