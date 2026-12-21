import sys, json; sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import akit as AK, numpy as np, fx
A = AK.alpha(); L = A["sc"]["ledger"]; by = A["by"]
rows = []
for d, tr in by.items():
    for t in tr:
        trig = float(t.get("trigger_t") or t["t_in"] - 1)
        F = fx.feats(d, trig, t["rr"]); F.update(day=d, book=t["src"], side=t["rr"], ret=float(t["ret_pct"]), t_in=t["t_in"]); rows.append(F)
json.dump(rows, open("rows.json", "w"))
print(len(rows), sum(r["ret"] <= 0 for r in rows), sum(r["ret"] >= 20 for r in rows))
keys = [k for k in rows[0] if k not in ("day", "book", "side", "ret", "t_in")]
def show(sel, name):
    R = [r for r in rows if sel(r)]
    if len(R) < 12: return
    print(f"\n=== {name}: {len(R)} trades, lost {sum(r['ret']<=0 for r in R)}, big {sum(r['ret']>=20 for r in R)}, sum ret {sum(r['ret'] for r in R):.0f}")
    for k in keys:
        v = np.array([r[k] for r in R]); q = np.quantile(v, [0, .2, .4, .6, .8, 1]); s = f"{k:10s}"
        for a, b in zip(q[:-1], q[1:]):
            S = [r for r in R if a <= r[k] <= b] if b == q[-1] else [r for r in R if a <= r[k] < b]
            if not S: s += " | (empty)             "; continue
            s += f" | <{b:7.1f} L{sum(r['ret']<=0 for r in S):2d} W{sum(0<r['ret']<20 for r in S):2d} B{sum(r['ret']>=20 for r in S):2d} {sum(r['ret'] for r in S):+5.0f}"
        print(s)
show(lambda r: True, "ALL")
for b in ("ts_c20_9y", "apex_edge", "noise_brk", "spot_orb45"):
    show(lambda r: r["book"] == b, b)
for sd in ("CE", "PE"):
    show(lambda r: r["side"] == sd, sd)
    show(lambda r: r["side"] == sd and r["book"] == "ts_c20_9y", "Leader " + sd)
