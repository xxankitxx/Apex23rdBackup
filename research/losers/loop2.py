"""1 Dec (night), loop 4-5: how the leader's WINNERS are held (trail width, holding clock, take-profit), and whether
late trades of a busy day differ. Same method and same bar as loop1.py (rules fixed before the results).

    py -3.13 research/losers/loop2.py            -> out/loop2.txt"""
import os
import pickle
import sys

import numpy as np

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apex import fastlab as FL                                            # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def variants():
    v = {"the book as it is": {}}
    for m in (0.6, 0.8, 1.25, 1.5, 2.0):
        v[f"Nifty trail x {m} (is 40 points, 25 on expiry day)"] = dict(trail=m)
    for m in (0.5, 2.0, 4.0):
        v[f"holding clock x {m} (is 90 min, 15 on expiry day)"] = dict(hold=m)
    for tp in (20, 30, 40, 60, 100):
        v[f"take profit at +{tp} %, every day"] = dict(tp=tp / 100.0)
    for tp in (40, 60, 100):
        v[f"take profit at +{tp} %, expiry day only"] = dict(tp=tp / 100.0, exp_only=True)
    for n in (6, 10, 15):
        v[f"no more than {n} trades a day"] = dict(cap=n)
    return v


def walk(D, sig, spec):
    P = dict(D["P"])
    if "trail" in spec:
        P["trail"] = P["trail"] * spec["trail"]
    if "hold" in spec:
        P["hold"] = int(P["hold"] * spec["hold"])
    if "tp" in spec and (D["dte0"] or not spec.get("exp_only")):
        P["tp"] = spec["tp"]
    tr = FL.run(D, sig, P=P)
    return tr[:spec["cap"]] if "cap" in spec else tr


def main():
    rows = [t for t in pickle.load(open(os.path.join(OUT, "trades.pkl"), "rb")) if t["book"] == "c20_9y"]
    days = sorted({t["day"] for t in rows})
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    V = variants(); res = {k: [] for k in V}; used = []
    for d in days:
        try:
            D = FL.load_day(d)
        except Exception:
            D = None
        if D is None:
            continue
        used.append(d)
        if len(used) == 1:
            P(f"the ladder's settings on {d}: {D['P']}")
        sig = sorted((int(round(float(t["t_in"]) - D["t_open"])) - 1, t["rr"], "x") for t in rows if t["day"] == d)
        for name, spec in V.items():
            res[name] += walk(D, sig, spec)
    h = len(used) // 2; first = set(used[:h])
    bd = FL.day_pct(res["the book as it is"]); top3 = set(sorted(bd, key=lambda d: -bd[d])[:3])
    P("  rule                                                             trades  won  lost  losers' sum   mean     day sum   change  1st half  2nd half  w/o 3 best  worst day")
    b = None
    for name, tr in res.items():
        dp = FL.day_pct(tr); r = np.array([t["ret"] for t in tr], float)
        s = sum(dp.values()); s1 = sum(v for d, v in dp.items() if d in first); s2 = s - s1
        s3 = sum(v for d, v in dp.items() if d not in top3); lost = int((r <= 0).sum())
        if b is None:
            b = (s, s1, s2, s3, lost)
        ok = s1 > b[1] and s2 > b[2] and s3 > b[3]
        P(f"  {name:64s} {len(r):5d} {int((r > 0).sum()):4d} {lost:5d}   {r[r <= 0].sum():+8.1f}   {r.mean():+5.2f} %  {s:+8.1f}  {s - b[0]:+7.1f}  {s1 - b[1]:+7.1f}   {s2 - b[2]:+7.1f}    {s3 - b[3]:+7.1f}    {min(dp.values()):+6.1f}"
          + ("   <== more money in both halves and without the best days" + (", fewer losers" if lost < b[4] else "") if ok else ""))
    P("")
    P("  the book as it is, by the trade's number in its day")
    by = {}
    for t in res["the book as it is"]:
        by.setdefault(t["day"], []).append(t["ret"])
    for lo, hi in ((1, 3), (4, 6), (7, 10), (11, 15), (16, 99)):
        r = np.array([x for v in by.values() for n, x in enumerate(v, 1) if lo <= n <= hi])
        if len(r):
            P(f"    trades {lo:2d} to {hi:2d}: {len(r):3d} trades on {sum(len(v) >= lo for v in by.values()):2d} days, won {int((r > 0).sum()):3d}, mean {r.mean():+5.2f} %, sum {r.sum():+7.1f}")
    open(os.path.join(OUT, "loop2.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
