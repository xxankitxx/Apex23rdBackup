"""1 Dec (late night), owner: "so many things and research on options available on the market".

Published intraday strategies NOT in the 14 Nov four-year search (which covered pullbacks, breakouts, opening
ranges of 15-60 minutes, gaps, the day's move at clock times, VWAP, squeezes, fades, volume bursts), built as
ENTRIES on the same bench: 984 sessions of 1-minute Nifty futures, a model weekly option bought at the money,
half the spread charged, the leader's exit ladder unless said. Non-expiry days (1-minute bars cannot judge expiry
breakouts). Found on sessions before 2025, judged on 2025 to 16 Oct 2026 (the recorded window left out).

  N  noise-area breakout       Zarattini, Aziz, Barbon 2024 (SPY): price leaves the band open x (1 +- the average
                               move from the open to that minute over the last 14 days); buy with the break
  G  first half-hour momentum  Gao, Han, Li, Zhou 2018: the move from yesterday's close to 09:45 gives the side of the last half hour
  B  rest-of-day momentum      Baltussen, Da, Lammers, Martens 2021: the move from yesterday's close to 14:55 gives the side
                               of the last half hour (dealers' hedging); also only after a large move
  F  first 5-minute candle     Zarattini, Aziz 2023: break of the first 5-minute range in that candle's direction

    py -3.13 research/published/pub1.py            -> research/published/out/pub1.txt"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = r"D:\ApexOptions"
W = os.path.join(ROOT, "data", "research", "14nov", "work")
sys.path.insert(0, ROOT); sys.path.insert(0, W)
import warnings; warnings.filterwarnings("ignore")
import lab1, h4                                                           # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
SPLIT, WINDOW = "2025-01-01", "2026-10-19"
LATE = dict(hold=25, trail=1e9, floor="none", stall=None)                 # in at 14:56, out at the 15:20 flat or the 15 % stop


def noise(D, prof, pc, marks_only, vw=False):
    o = D["o"][0]; c = D["c"]
    up = max(o, pc) * (1 + prof); dn = min(o, pc) * (1 - prof)
    sig, state = [], 0
    for b in range(5, 345):
        if marks_only and (b - 15) % 30 != 0:                             # 09:30, 10:00, ... as in the paper
            continue
        s = 1 if c[b] > up[b] else -1 if c[b] < dn[b] else 0
        if s != 0 and s != state:
            sig.append((b, "CE" if s > 0 else "PE", "noise"))
        state = s
    return sig


def variants(ALL):
    idx = {D["day"]: i for i, D in enumerate(ALL)}
    def ctx(D):
        i = idx[D["day"]]
        if i < 14:
            return None
        prev = ALL[i - 14: i]
        prof = np.mean([np.abs(p["c"] / p["o"][0] - 1.0) for p in prev], axis=0)
        rng = float(np.median([p["h"].max() - p["l"].min() for p in prev]))
        return dict(prof=prof, pc=float(ALL[i - 1]["c"][-1]), rng=rng)

    def N(marks, k=1.0):
        return lambda D, x: noise(D, k * x["prof"], x["pc"], marks)

    def G(D, x):
        r = D["c"][30] - x["pc"]
        return [(340, "CE" if r > 0 else "PE", "gao")] if r != 0 else []

    def B(z):
        def f(D, x):
            r = D["c"][340] - x["pc"]
            return [(340, "CE" if r > 0 else "PE", "rod")] if abs(r) > z * x["rng"] else []
        return f

    def GB(D, x):                                                         # both agree (Gao's stronger case)
        a, b = D["c"][30] - x["pc"], D["c"][340] - D["c"][30]
        return [(340, "CE" if a > 0 else "PE", "both")] if a * b > 0 else []

    def F5(D, x):
        o, c5 = D["o"][0], D["c"][4]
        hi, lo = D["h"][:5].max(), D["l"][:5].min()
        if c5 == o:
            return []
        for b in range(5, 120):
            if c5 > o and D["c"][b] > hi:
                return [(b, "CE", "f5")]
            if c5 < o and D["c"][b] < lo:
                return [(b, "PE", "f5")]
        return []

    V = [("N noise-area break, checked every minute", N(False), {}),
         ("N noise-area break, checked on the half hours", N(True), {}),
         ("N noise-area break, half hours, band x 1.5", N(True, 1.5), {}),
         ("N noise-area break, half hours, held to the close", N(True), dict(hold=330, trail=1e9, floor="none", stall=None)),
         ("N noise-area break, half hours, stop only + 60 % target", N(True), dict(hold=330, trail=1e9, floor="none", stall=None, tp=0.60)),
         ("G first half hour gives the side of the last half hour", G, LATE),
         ("B the day to 14:55 gives the side of the last half hour", B(0.0), LATE),
         ("B the same, only after a move over 0.5 of a usual range", B(0.5), LATE),
         ("B the same, only after a move over 1.0 of a usual range", B(1.0), LATE),
         ("G+B first half hour and the rest of the day agree", GB, LATE),
         ("F first 5-minute candle's direction, break of its range", F5, {}),
         ("F the same, held to the close", F5, dict(hold=330, trail=1e9, floor="none", stall=None))]
    return V, ctx


def main():
    os.makedirs(OUT, exist_ok=True)
    lines = []
    def P(s=""):
        print(s, flush=True); lines.append(s)
    ALL = [D for D in h4.load() if D["day"] < WINDOW]
    V, ctx = variants(ALL)
    rows = []
    for D in ALL:
        if D["dte0"]:
            continue
        x = ctx(D)
        if x is None:
            continue
        for name, f, kw in V:
            try:
                for t in lab1.run(D, f(D, x), model=True, **kw):
                    rows.append(dict(variant=name, day=D["day"], ret=float(t["ret"]), side=t.get("side"), b_in=t.get("b_in"), b_out=t.get("b_out"), why=t.get("why")))
            except TypeError as e:
                rows.append(dict(variant=name, day="ERR", ret=0.0, why=repr(e)))
    T = pd.DataFrame(rows); T.to_parquet(os.path.join(OUT, "pub1.parquet"))
    err = T[T.day == "ERR"]
    if len(err):
        P("errors: " + "; ".join(sorted(set(err.why))))
    T = T[T.day != "ERR"]
    P(f"{T.day.nunique()} non-expiry sessions, {T.day.min()} to {T.day.max()}; found before {SPLIT}, judged after")
    P("  strategy                                                   | found: trades  won   mean   t   day sum | judged: trades  won   mean    t   day sum | by year (mean % a trade)")
    for name, _f, _kw in V:
        x = T[T.variant == name]
        if not len(x):
            P(f"  {name:58s} | no trades"); continue
        def blk(y):
            if not len(y):
                return "     0    -      -     -        -"
            dsum = y.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r / 100) - 1)).sum()
            t = y.ret.mean() / (y.ret.std() / np.sqrt(len(y))) if len(y) > 2 and y.ret.std() > 0 else 0
            return f"{len(y):6d} {100 * (y.ret > 0).mean():3.0f} % {y.ret.mean():+6.2f} {t:+5.1f} {dsum:+8.1f}"
        a, b = x[x.day < SPLIT], x[x.day >= SPLIT]
        yr = " ".join(f"{y}:{g.ret.mean():+.1f}" for y, g in x.groupby(x.day.str[:4]))
        ok = len(a) > 50 and len(b) > 50 and a.ret.mean() > 0 and b.ret.mean() > 0
        P(f"  {name:58s} | {blk(a)} | {blk(b)} | {yr}" + ("   <== above zero in both" if ok else ""))
    open(os.path.join(OUT, "pub1.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
