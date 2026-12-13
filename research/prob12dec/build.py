"""12 Dec (owner: "improve the way probability calculation is done ... Check it against all the trades that were taken on
every taped day. There is no proof ..."). One row per trade of the account's books (every trigger they took, 36 counted
days) with (1) what the card said at entry, (2) what the option then did, second by second (apex.fastlab rows).
Reads only. -> out/rows.pkl"""
import os, pickle, sys
import numpy as np
ROOT = r"D:\ApexOptions"; sys.path.insert(0, ROOT)
from apex import fastlab as FL
HERE = os.path.dirname(os.path.abspath(__file__))
A = pickle.load(open(os.path.join(ROOT, "research", "losses12dec", "out", "acct.pkl"), "rb"))
BOOKS = ("ts_c20_9y", "c20_9y", "apex_edge", "spot_orb45", "noise_brk")
acct = {(t["day"], t["src"], round(t["t_in"])) for t in A["trades"]}
rows = []
for d in sorted(A["books"]):
    D = FL.load_day(d); K = D["K"].astype(float)
    for b in BOOKS:
        for t in A["books"][d].get(b, []):
            k = float(t["key"].split("|")[3]); j = int(np.argmin(np.abs(K - k)))
            r0 = int(round(t["t_in"] - D["t_open"])); r1 = int(round(t["t_out"] - D["t_open"]))
            if abs(K[j] - k) > 0.5 or r0 < 0 or r1 >= FL.N or r1 <= r0: continue
            c = 0 if t["rr"] == "CE" else 1
            bid = D["opt"][r0:, j, c, 0].astype(float)
            ok = np.isfinite(bid) & (bid > 0)
            if ok.sum() < 5: continue
            idx = np.where(ok, np.arange(len(bid)), 0); np.maximum.accumulate(idx, out=idx); bid = bid[idx]
            if not ok[0]: bid[: int(np.argmax(ok))] = bid[int(np.argmax(ok))]
            e = float(t["entry"]); g = 100.0 * (bid / e - 1.0); n = r1 - r0
            cv = t.get("conviction") or {}; rc = cv.get("reach") or {}; fc = t.get("fc") or {}
            rows.append(dict(day=d, kind=A["kind"][d], book=b, t_in=t["t_in"], rr=t["rr"], ret=float(t["ret_pct"]), n=n, g=g.astype(np.float32),
                             in_account=(d, b, round(t["t_in"])) in acct, expiry_day=t["key"].split("|")[2] == d,
                             p10=cv.get("p_10"), p20=cv.get("p_20"), p30=cv.get("p_30"), score=cv.get("score"), tier=cv.get("tier"), status=cv.get("probability_status"),
                             p_stop=rc.get("p_stop_first"), p_clock=rc.get("p_clock"), stop_pct=rc.get("stop_pct"), minutes=rc.get("minutes"), ver=rc.get("version"),
                             pT=fc.get("pT"), pA=fc.get("pA"), delta=t.get("delta_in"), iv=t.get("iv_in"), dte=t.get("dte_in"), entry=e,
                             sigma=rc.get("sigma_pts_root_min"), need=rc.get("need"), time_in=t.get("time_in")))
pickle.dump(rows, open(os.path.join(HERE, "out", "rows.pkl"), "wb"))
import collections
print(len(rows), collections.Counter((r["book"], r["kind"]) for r in rows))
print("with card chances", sum(r["p10"] is not None for r in rows), collections.Counter((r["ver"], r["status"]) for r in rows).most_common(8), "with pT", sum(r["pT"] is not None for r in rows))
