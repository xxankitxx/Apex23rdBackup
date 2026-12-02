"""1 Dec (night), owner: "keep working in loops till you find a proper solution" (more profit AND fewer losing trades).

Loop 1-3 on the LEADER's trades (c20_9y's recorded entry seconds, 26 replayed days + 30 Nov), walked by apex.fastlab
on the recorded option quotes with the book's own exit ladder, one position at a time. No replay. Every rule below
was written before any result was seen. A rule is marked only if it is better in BOTH halves of the days, still
better with the three best days left out, AND has fewer losing trades.

  loop 1  the stop and early exits: a tighter premium stop; out if under a level after N seconds; out if never up
          after N seconds; out when Nifty itself has gone Y points against the trade (doc 122: 90-97 % of an
          option's fall is Nifty reversing)
  loop 2  the strike: the same entries on a deeper in-the-money option (smaller % swings both ways)
  loop 3  after losses: what the next trade does after 1, 2, 3 losers in a row that day (measured, and as a rule:
          after k losers in a row the next entry must be on the OTHER side)

    py -3.13 research/losers/loop1.py            -> out/loop1.txt"""
import os
import pickle
import sys

import numpy as np

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT)
from apex import fastlab as FL                                            # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def x_under(n, lv):
    def f(c):
        m = np.zeros(c["L"], bool)
        if n < c["L"] and c["b"][n] < c["e"] * (1 + lv / 100.0):
            m[n] = True
        return (f"UNDER{n}", m)
    return f


def x_neverup(n, up):
    def f(c):
        m = np.zeros(c["L"], bool)
        if n < c["L"] and c["g"][n] < up / 100.0:
            m[n] = True
        return (f"NEVERUP{n}", m)
    return f


def x_nifty(y):
    def f(c):
        return (f"NIFTY{y}", (c["f"][0] - c["f"]) >= y)                    # f = the forward, signed to the trade
    return f


def variants():
    v = {"the book as it is": {}}
    for s in (6, 8, 10, 12, 20):
        v[f"premium stop {s} % (is 15 %)"] = dict(P=dict(sl=s / 100.0))
    for n in (30, 60, 120, 300):
        for lv in (0, -3):
            v[f"out at {n} s if the option is under {lv:+d} %"] = dict(extra=x_under(n, lv))
    for n, up in ((120, 2), (300, 3), (600, 3), (900, 5)):
        v[f"out at {n} s if it was never {up} % up"] = dict(extra=x_neverup(n, up))
    for y in (8, 12, 16, 20, 25):
        v[f"out when Nifty is {y} points against the trade"] = dict(extra=x_nifty(y))
    for d in (0.60, 0.70, 0.80, 0.90):
        v[f"strike with delta {d:.2f} (deeper in the money)"] = dict(dt=d)
    for k in (1, 2, 3):
        v[f"after {k} loser(s) in a row, the next entry must be the other side"] = dict(flip=k)
    return v


def walk(D, sig, spec):
    P = dict(D["P"], **spec.get("P", {}))
    if "flip" not in spec:
        return FL.run(D, sig, P=P, extra=spec.get("extra"), dt=spec.get("dt"))
    out, free, run_l, last_side = [], P["t0"], 0, None
    for i, side, tag in sig:
        if i < free or i > P["t1"]:
            continue
        if run_l >= spec["flip"] and side == last_side:
            continue
        j = FL.pick(D, i, side)
        t = FL.exit_ladder(D, i, side, j, P) if j is not None else None
        if t is None:
            continue
        t["day"] = D["day"]; out.append(t); free = t["i_out"] + P["cool"]
        run_l = run_l + 1 if t["ret"] <= 0 else 0
        last_side = side
    return out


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
        sig = sorted((int(round(float(t["t_in"]) - D["t_open"])) - 1, t["rr"], "x") for t in rows if t["day"] == d)
        for name, spec in V.items():
            res[name] += walk(D, sig, spec)
    h = len(used) // 2; first = set(used[:h])
    base_dp = FL.day_pct(res["the book as it is"])
    top3 = set(sorted(base_dp, key=lambda d: -base_dp[d])[:3])
    P(f"c20_9y's recorded entries on {len(used)} days ({used[0]} to {used[-1]}); halves split at {used[h]}; three best days: {' '.join(sorted(top3))}")
    P("  rule                                                             trades  won  lost  losers' sum   mean     day sum   change  1st half  2nd half  w/o 3 best  worst day")
    b = None; keep = {}
    for name, tr in res.items():
        dp = FL.day_pct(tr); r = np.array([t["ret"] for t in tr], float)
        s = sum(dp.values()); s1 = sum(v for d, v in dp.items() if d in first); s2 = s - s1
        s3 = sum(v for d, v in dp.items() if d not in top3)
        lost = int((r <= 0).sum())
        if b is None:
            b = (s, s1, s2, s3, lost)
        ok = s1 > b[1] and s2 > b[2] and s3 > b[3] and lost < b[4]
        keep[name] = dict(n=len(r), lost=lost, s=s, ch=s - b[0], ch1=s1 - b[1], ch2=s2 - b[2], ch3=s3 - b[3], ok=ok)
        P(f"  {name:64s} {len(r):5d} {int((r > 0).sum()):4d} {lost:5d}   {r[r <= 0].sum():+8.1f}   {r.mean():+5.2f} %  {s:+8.1f}  {s - b[0]:+7.1f}  {s1 - b[1]:+7.1f}   {s2 - b[2]:+7.1f}    {s3 - b[3]:+7.1f}    {min(dp.values()):+6.1f}"
          + ("   <== more money in both halves, without the best days, and fewer losers" if ok else ""))
    # loop 3, measured: the trade after a run of losers (the book as it is)
    P("")
    P("  the book as it is: the trade that follows k losers in a row on that day")
    by = {}
    for t in res["the book as it is"]:
        by.setdefault(t["day"], []).append(t)
    st = {}
    for d, tr in by.items():
        k = 0; prev = None
        for t in tr:
            same = prev is not None and t["side"] == prev
            st.setdefault((min(k, 3), "same side" if same else "other side / first"), []).append(t["ret"])
            k = k + 1 if t["ret"] <= 0 else 0; prev = t["side"]
    for key in sorted(st):
        r = np.array(st[key])
        P(f"    after {key[0]}{'+' if key[0] == 3 else ''} loser(s), {key[1]:20s}: {len(r):3d} trades, won {int((r > 0).sum()):3d}, mean {r.mean():+5.2f} %, sum {r.sum():+7.1f}")
    pickle.dump(dict(res=res, keep=keep, used=used), open(os.path.join(OUT, "loop1.pkl"), "wb"))
    open(os.path.join(OUT, "loop1.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
