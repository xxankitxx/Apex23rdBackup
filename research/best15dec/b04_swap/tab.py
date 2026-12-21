"""Round 0: conductor_alpha's losers against its winners (book, hour, minutes held, days to expiry, peak before the end)."""
import sys, os, json, datetime as dt
sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import numpy as np, akit as AK
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
A = AK.alpha(); by = A["by"]
D = lambda s: dt.date.fromisoformat(s)
def days_out(day): return min((D(e) - D(day)).days for e in list(AK.BK.EXPIRY) + ["2026-12-15"] if D(e) >= D(day))
rows = []
for d in AK.K.DAYS:
    for t in by[d]:
        p = AK.path(d, t); e = float(t["entry"]); n = int(round(t["t_out"] - t["t_in"]))
        seg = np.asarray(p[1:n + 1], float) if p is not None else np.array([e])
        seg = seg[np.isfinite(seg)]
        pk = 100 * (seg.max() / e - 1) if len(seg) else 0; tr = 100 * (seg.min() / e - 1) if len(seg) else 0
        tpk = int(np.nanargmax(np.asarray(p[1:n + 1], float))) / 60 if p is not None and len(seg) else 0
        f0 = AK.fut(d, t["t_in"]); op = AK.fut(d, AK.tape(d)["t_open"] + 60)
        sgn = 1 if t["rr"] == "CE" else -1
        rows.append(dict(day=d, book=t["src"], fam=AK.fam(t["src"]), side=t["rr"], hour=round(AK.tod(t["t_in"]), 2), held=round(n / 60, 1), dte=days_out(d),
                         ret=round(100 * (t["exit"] / e - 1), 2), peak=round(pk, 1), trough=round(tr, 1), tpeak=round(tpk, 1), with_day=round(sgn * (f0 - op), 1), reason=t.get("reason"), entry=round(e, 1)))
json.dump(rows, open(os.path.join(HERE, "tab.json"), "w"), indent=0)
L = [r for r in rows if r["ret"] <= 0]; W = [r for r in rows if r["ret"] > 0]
print(len(rows), len(L), len(W))
def tabl(key, name):
    c = defaultdict(lambda: [0, 0, 0.0]); 
    for r in rows:
        k = key(r); c[k][0] += r["ret"] <= 0; c[k][1] += 1; c[k][2] += r["ret"]
    print("--", name)
    for k in sorted(c): print(f"   {str(k):22s} lost {c[k][0]:3d}/{c[k][1]:3d}  sum ret {c[k][2]:8.1f}")
tabl(lambda r: r["book"], "book"); tabl(lambda r: int(r["hour"]), "hour"); tabl(lambda r: r["dte"], "days to expiry")
tabl(lambda r: (r["book"][:6], r["dte"]), "book x dte"); tabl(lambda r: (r["book"][:6], int(r["hour"])), "book x hour")
tabl(lambda r: min(int(r["held"] // 5) * 5, 60), "held (min, 5s)"); tabl(lambda r: (r["book"][:6], r["with_day"] > 0), "book x with the day's move")
tabl(lambda r: (r["book"][:6], r["side"]), "book x side"); tabl(lambda r: r["reason"], "exit reason")
print("losers: peak before losing"); 
for lo, hi in [(-1, 1), (1, 3), (3, 5), (5, 8), (8, 12), (12, 20), (20, 999)]:
    print(f"   peak {lo:3d}..{hi:3d}%: losers {sum(lo <= r['peak'] < hi for r in L):3d}  winners {sum(lo <= r['peak'] < hi for r in W):3d}  winners' sum ret {sum(r['ret'] for r in W if lo <= r['peak'] < hi):.0f}")
print("winners' trough"); 
for lo, hi in [(-99, -12), (-12, -8), (-8, -5), (-5, -3), (-3, -1), (-1, 1)]:
    print(f"   trough {lo}..{hi}: losers {sum(lo <= r['trough'] < hi for r in L):3d} winners {sum(lo <= r['trough'] < hi for r in W):3d}")
for r in L: print(r["day"], f"{r['book']:11s}", r["side"], f"{r['hour']:5.2f} held {r['held']:5.1f} dte {r['dte']} ret {r['ret']:6.1f} peak {r['peak']:5.1f}@{r['tpeak']:4.1f} wd {r['with_day']:6.1f}", r["reason"])
