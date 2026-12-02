"""1 Dec (evening): c20_9y bought cheaper, or bought only after the option confirms, with the book's OWN exit ladder.

an.py changed the entry price and kept each trade's recorded exit, which is unfair to a later or lower entry (its stop
and its floors sit elsewhere). Here every variant is walked by apex.fastlab with the c20 exit ladder
(apex.fastlab.exit_ladder: -15 % stop, the forward trail, the profit floors, the clock), entries one position at a
time, on the recorded quotes. The first line re-walks the book's own entry seconds the same way, so the comparison is
like with like. fastlab is a research twin, not the engine.

    py -3.13 research/losers/an2.py            -> out/an2.txt"""
import os
import pickle
import sys

import numpy as np

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT)
from apex import fastlab as FL                                            # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def variants():
    v = {"the book's own entry seconds": ("base", None)}
    for x, w in ((1.0, 30), (1.0, 120), (2.0, 120), (2.0, 600), (3.0, 600), (5.0, 600)):
        v[f"bid {x:.0f} % lower, wait {w} s, else no trade"] = ("limit", (x, w))
    # a bid under the price that is NOT left to miss the trade: no fill in the wait -> buy at the ask then
    for x, w in ((0.5, 10), (1.0, 10), (1.0, 30), (2.0, 30), (1.0, 60), (2.0, 60), (3.0, 60), (2.0, 120)):
        v[f"bid {x:g} % lower for {w} s, then buy at the market"] = ("chase", (x, w))
    for n, lv in ((30, 0.0), (60, 0.0), (120, 0.0), (60, 2.0), (120, -2.0)):
        v[f"buy {n} s later only if the option is {lv:+.0f} % or better"] = ("confirm", (n, lv))
    return v


def signals(D, T, kind, arg):
    out = []
    for t in T:
        r0 = int(round(float(t["t_in"]) - D["t_open"])) - 1
        side = t["rr"]
        j = FL.pick(D, r0, side)
        if j is None or r0 + 2 >= FL.N:
            continue
        c = 0 if side == "CE" else 1
        ask, bid = D["opt"][:, j, c, 1].astype(float), D["opt"][:, j, c, 0].astype(float)
        e = ask[r0 + 1]
        if not np.isfinite(e):
            continue
        if kind == "base":
            out.append((r0, side, "x"))
        elif kind == "limit":
            x, w = arg
            with np.errstate(invalid="ignore"):
                hit = np.flatnonzero(ask[r0 + 2: r0 + 2 + w] <= e * (1 - x / 100.0))
            if len(hit):
                out.append((r0 + 1 + int(hit[0]), side, "x"))
        elif kind == "chase":
            x, w = arg
            with np.errstate(invalid="ignore"):
                hit = np.flatnonzero(ask[r0 + 2: r0 + 2 + w] <= e * (1 - x / 100.0))
            out.append((r0 + 1 + int(hit[0]) if len(hit) else r0 + w, side, "x"))
        else:
            n, lv = arg
            b = bid[min(r0 + n, FL.N - 1)]
            if np.isfinite(b) and b >= e * (1 + lv / 100.0):
                out.append((r0 + n, side, "x"))
    return sorted(out)


def main():
    rows = [t for t in pickle.load(open(os.path.join(OUT, "trades.pkl"), "rb")) if t["book"] == "c20_9y"]
    days = sorted({t["day"] for t in rows}); h = len(days) // 2
    first = set(days[:h])
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    res = {k: [] for k in variants()}
    for d in days:
        D = FL.load_day(d)
        if D is None:
            continue
        T = [t for t in rows if t["day"] == d]
        for name, (kind, arg) in variants().items():
            res[name] += FL.run(D, signals(D, T, kind, arg))
    P(f"c20_9y: {len(rows)} recorded entries on {len(days)} days, each variant walked with the c20 exit ladder")
    P("    rule                                                  trades   won   lost   mean     day sum    change   first half   second half   worst day")
    base = None
    for name, tr in res.items():
        dp = FL.day_pct(tr)
        r = np.array([t["ret"] for t in tr], float)
        s = sum(dp.values()); s1 = sum(v for d, v in dp.items() if d in first); s2 = s - s1
        if base is None:
            base = (s, s1, s2)
        P(f"    {name:52s} {len(r):5d}  {int((r > 0).sum()):4d}  {int((r <= 0).sum()):4d}  {r.mean() if len(r) else 0:+6.2f} %  {s:+8.1f}  {s - base[0]:+8.1f}    "
          f"{s1 - base[1]:+8.1f}      {s2 - base[2]:+8.1f}     {min(dp.values()) if dp else 0:+7.1f}"
          + ("   <- better in both halves" if s1 > base[1] and s2 > base[2] else ""))
    open(os.path.join(OUT, "an2.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
