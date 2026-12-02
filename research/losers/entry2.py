"""1 Dec (late night): the one pattern entry1.py showed in both samples (the leader's trades do WORST when everything
agrees with them, and better against the day's move) put to four years of 1-minute Nifty futures (the 14 Nov lab's
pattern trades, 690 non-expiry days before the recorded window, none of it used to find this).
Readings at the bar before entry, signed to the trade: the day's move from the open, the side of VWAP, the place in
the day's range. Fixed before the result: the three yes/no readings, "all three with the trade", and by year.

    py -3.13 research/losers/entry2.py            -> out/entry2.txt"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loop3 as L3                                                        # noqa: E402

H1 = os.path.join(L3.ROOT, "data", "research", "14nov", "work", "h1")


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    C = pd.read_parquet(os.path.join(H1, "composite.parquet"))
    C = C[(C.set == "pattern alone") & (C.day < L3.WINDOW_FROM)].sort_values(["day", "b_in"])
    F = pd.read_parquet(os.path.join(H1, "fut.parquet"))
    F = F[F.expiry == F.groupby("day").expiry.transform("min")].sort_values(["day", "ts"])
    bars = {d: g.reset_index(drop=True) for d, g in F.groupby("day")}
    rows = []
    for d, g in C.groupby("day"):
        b = bars.get(d)
        if b is None:
            continue
        taken, seen = [], []
        tp = ((b.h + b.l + b.c) / 3 * b.v).cumsum() / b.v.cumsum().replace(0, np.nan)
        hi, lo = b.h.cummax(), b.l.cummin()
        for r in g.to_dict("records"):
            t = dict(side=r["side"], ret=float(r["ret"]), i_in=int(r["b_in"]) * 60, i_out=int(r["b_out"]) * 60)
            keep = not L3.r_live(t, taken, seen)
            if keep:
                taken.append(t)
            seen.append(t)
            i = int(r["b_in"]) - 1
            if i < 1 or i >= len(b):
                continue
            s = 1 if r["side"] == "CE" else -1
            c = float(b.c[i]); rng = float(hi[i] - lo[i])
            pos = (c - float(lo[i])) / rng if rng > 0 else 0.5
            rows.append(dict(day=d, ret=t["ret"], keep=keep, move=s * (c - float(b.o[0])) > 0, vwap=s * (c - float(tp[i])) > 0,
                             top=(pos if s > 0 else 1 - pos) >= 0.8, share=s * (c - float(b.o[0])) / rng if rng > 0 else 0.0))
    D = pd.DataFrame(rows); D["all3"] = D.move & D.vwap & D.top; D["none"] = ~D.move & ~D.vwap
    D["year"] = D.day.str[:4]
    for nm, X in (("every pattern trade", D), ("with the same-side rule applied", D[D.keep])):
        P(""); P(f"{nm}: {len(X)} trades on {X.day.nunique()} days, {100 * (X.ret > 0).mean():.0f} % won, mean {X.ret.mean():+.2f} %")
        P("  reading                                        yes: trades  won    mean  |  no: trades  won    mean  | yes minus no, by year")
        for k, lab in (("move", "the day's move with the trade"), ("vwap", "price on the trade's side of VWAP"),
                       ("top", "price in the trade's end of the day's range"), ("all3", "all three with the trade"),
                       ("none", "against the day's move and against VWAP")):
            a, b = X[X[k]], X[~X[k]]
            yr = " ".join(f"{y}:{X[(X.year == y) & X[k]].ret.mean() - X[(X.year == y) & ~X[k]].ret.mean():+.1f}" for y in sorted(X.year.unique()))
            P(f"  {lab:46s} {len(a):6d} {100 * (a.ret > 0).mean():4.0f} % {a.ret.mean():+6.2f}  |  {len(b):6d} {100 * (b.ret > 0).mean():4.0f} % {b.ret.mean():+6.2f}  | {yr}")
    open(os.path.join(L3.OUT, "entry2.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
