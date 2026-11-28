"""s11: a side look that the trend work suggested. Does the LIVE account lose by trading against the day's move?
For each of the live account's trades on the 12 fastlab sessions: the day's move at the entry second (smoothed forward
minus the day's first) and whether the trade was with it or against it; then the same on the photograph (all 13
sessions), where the nearest items are listed and tested with lab.veto_test. Descriptive; the trend aspect proper
belongs to agent a02."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a15_new_trend")
import numpy as np
import runlib as R
import gridlib as GL
import slim
from runlib import lab

base = R.base_account()
rows = []
for day in slim.days():
    D, L = slim.load(day)
    fs = GL.ema(L.fwd)
    o = fs[np.isfinite(fs)][0]
    for t in base[day]["trades"]:
        i = int(t["t_in"] - L.t_open)
        mv = fs[i] - o
        sg = 1 if t["rr"] == "CE" else -1
        rows.append(dict(day=day, i=i, rr=t["rr"], ret=float(t["ret_pct"]), mv=float(mv), rel=float(mv / o), with_=bool(sg * mv > 0), dte0=bool(L.dte0)))
    del D, L


def cell(v):
    return f"{len(v):3d} trades, {sum(x > 0 for x in v):2d} winners, sum {sum(v):+7.1f}, mean {np.mean(v):+5.1f}" if v else "  0 trades"


print("the live account's 102 trades on the 12 fastlab sessions, by the day's move at the entry")
for label, sel in (("all", lambda r: True), ("normal days", lambda r: not r["dte0"]), ("expiry days", lambda r: r["dte0"])):
    for thr in (0.0, 0.0015, 0.004):
        w = [r["ret"] for r in rows if sel(r) and abs(r["rel"]) >= thr and r["with_"]]
        a = [r["ret"] for r in rows if sel(r) and abs(r["rel"]) >= thr and not r["with_"]]
        print(f"  {label:<12} day move >= {100 * thr:.2f} %: WITH {cell(w)} | AGAINST {cell(a)}")
for h0, h1 in ((0, 45), (45, 165), (165, 400)):
    w = [r["ret"] for r in rows if not r["dte0"] and h0 * 60 <= r["i"] < h1 * 60 and abs(r["rel"]) >= 0.004 and r["with_"]]
    a = [r["ret"] for r in rows if not r["dte0"] and h0 * 60 <= r["i"] < h1 * 60 and abs(r["rel"]) >= 0.004 and not r["with_"]]
    print(f"  normal days, minutes {h0}-{h1} after 09:15, day move >= 0.40 %: WITH {cell(w)} | AGAINST {cell(a)}")
print("  by session, normal days, day move >= 0.40 %, AGAINST the day:")
for day in sorted({r["day"] for r in rows}):
    a = [r["ret"] for r in rows if r["day"] == day and not r["dte0"] and abs(r["rel"]) >= 0.004 and not r["with_"]]
    if a:
        print(f"    {day}: {cell(a)}")

df = lab.trades()
cols = [c for c in df.columns if c.startswith("w_") and any(k in c for k in ("open", "day_ret", "day_chg", "from_open", "mv_day", "gap"))]
print("\nphotograph items that could say the same thing:", cols)
c = df[df.book == "conductor"]
for col in cols:
    print(f"  {col}: filled on {int(c[col].notna().sum())} of {len(c)} live-account trades; sample {c[col].dropna().head(3).tolist()}")
