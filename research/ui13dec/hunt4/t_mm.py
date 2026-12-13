import sys, json, math
sys.path.insert(0, r"D:\ApexOptions")
import numpy as np
from apex.engine import moneymap as mm, indpanel as ipm

def pain(ch, X):
    return sum(v.get("call",0)*max(X-int(k),0)+v.get("put",0)*max(int(k)-X,0) for k,v in ch.items())

# 1. the 30-minute label in the first minutes
ch = {str(k): {"call": 1000.0*(1+abs(k-26000)/50), "put": 2000.0} for k in range(25500, 26501, 50)}
q = {(k, rr): 50.0 for k in range(25800, 26201, 50) for rr in ("CE","PE")}
L = mm.Live("2026-12-08", "2026-12-08")
v = L.minute(0, 26010.0, ch, q, 2.0)
print("m0  f30", v["f30"], "chg30", v["call"]["near_oi_chg30"])
ch2 = {k: {"call": x["call"]*1.10, "put": x["put"]} for k, x in ch.items()}
v = L.minute(3, 26040.0, ch2, q, 2.0)
print("m3 (09:19) f30", v["f30"], "call chg30", v["call"]["near_oi_chg30"], "t", v["t"])
# 2. slope against the true cost of 100 points
real = json.load(open(r"D:\ApexOptions\research\ui13dec\hunt4\mm_snap.json"))
rows = {r["k"]: {"call": r["c"]["oi"], "put": r["p"]["oi"]} for r in real["rows"]}
F = real["F"]
print("file slope_cr_100", real["slope_cr_100"], " rows-only local slope x100:",
      (sum(v["call"] for k,v in rows.items() if k<F)-sum(v["put"] for k,v in rows.items() if k>=F))*100/1e7,
      " rows-only true pain(F+100)-pain(F):", (pain(rows,F+100)-pain(rows,F))/1e7, " pain(F)-pain(F-100):", (pain(rows,F)-pain(rows,F-100))/1e7)
ks = sorted(rows); print("rows-only max pain", min(ks, key=lambda x: pain(rows,x)), "file", real["maxpain"])
# same on a synthetic chain through the module
L = mm.Live("d","e"); v = L.minute(10, F, {str(k):x for k,x in rows.items()}, {}, None)
print("module on rows: maxpain", v["maxpain"], "slope", v["slope_cr_100"], "cwall", v["cwall"], "pwall", v["pwall"])
# 3. put-only chain, zero OI, one strike, no quotes
for name, c in (("put only", {str(k): {"put": 500.0} for k in range(25900, 26101, 50)}),
                ("zero oi", {str(k): {"call": 0.0, "put": 0.0} for k in range(25900, 26101, 50)}),
                ("one strike", {"26000": {"call": 5.0, "put": 7.0}}),
                ("float keys", {"26000.0": {"call": 5.0, "put": 7.0}, "26050.0": {"call": 9.0, "put": 1.0}})):
    L = mm.Live("d","e")
    try:
        v = ipm._clean(L.minute(5, 26010.0, c, {}, None))
        print(name, "| maxpain", v["maxpain"], "slope", v["slope_cr_100"], "cwall", v["cwall"], "pwall", v["pwall"], "call", v["call"]["pnl_cr"], v["call"]["collected_cr"], "rows", len(v["rows"]), v["rows"][0]["c"] if v["rows"] else None)
    except Exception as e:
        print(name, "RAISED", repr(e))
json.dump(ipm._clean(v), open(r"D:\ApexOptions\research\ui13dec\hunt4\mm_edge.json","w"))
