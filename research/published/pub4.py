"""1 Dec (late night): "the day after an unusually wide day" (pub3.py: the worst third for the leader's pattern and for
the noise breakout, in both periods of the four years; the recorded days agree: 5 such days, 20 of 29 leader trades
lost). Put to the strictest sample: the per-second year with the REAL classes (135 normal days, model chain) and the
48 expiry days on real option seconds, same-side rule on. Cut fixed from the four-year FOUND years: yesterday's
range over 1.29 x the middle range of the 14 sessions before today. Also by year on the four years (day sums).

    py -3.13 research/published/pub4.py            -> research/published/out/pub4.txt"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = r"D:\ApexOptions"
sys.path.insert(0, os.path.join(ROOT, "research", "losers")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loop3 as L3                                                        # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
CUT = 1.29


def wide_map():
    F = pd.read_parquet(os.path.join(ROOT, "data", "research", "14nov", "work", "h1", "fut.parquet"))
    F = F[F.expiry == F.groupby("day").expiry.transform("min")]
    dr = {d: float((g.h.max() - g.l.min()) / g.c.iloc[-1]) for d, g in F.groupby("day") if len(g) >= 300}
    order = sorted(dr); out = {}
    for i, d in enumerate(order):
        if i >= 14:
            prev = [dr[x] for x in order[i - 14: i]]
            out[d] = prev[-1] / float(np.median(prev))
    return out


def show(P, name, by, W):
    days = sorted(d for d in by if d in W); h = set(days[: len(days) // 2])
    P(f"  {name}: {len(days)} days")
    for lab, sel in (("after a wide day", lambda d: W[d] > CUT), ("every other day", lambda d: W[d] <= CUT)):
        dd = [d for d in days if sel(d)]
        tr = {d: L3.filt(by[d], L3.r_live) for d in dd}
        r = np.array([t["ret"] for d in dd for t in tr[d]])
        ds = {d: L3.day_pct(tr[d]) for d in dd}
        s1 = sum(v for d, v in ds.items() if d in h); s2 = sum(ds.values()) - s1
        P(f"    {lab:18s} {len(dd):4d} days, {len(r):4d} trades, {int((r <= 0).sum()):4d} losing ({100 * (r <= 0).mean():.0f} %), mean {r.mean():+5.2f} %, "
          f"day sum {s1 + s2:+8.1f} (halves {s1:+7.1f} / {s2:+7.1f}), a day {np.mean(list(ds.values())):+5.2f}, days up {sum(v > 0 for v in ds.values())} down {sum(v < 0 for v in ds.values())}")


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    W = wide_map()
    P("PER-SECOND YEAR (same-side rule on)")
    for k, by in L3.year_sets().items():
        show(P, k, by, W)
    P(""); P("FOUR YEARS, the leader's pattern on 1-minute bars (same-side rule on), by year")
    C = pd.read_parquet(os.path.join(ROOT, "data", "research", "14nov", "work", "h1", "composite.parquet"))
    C = C[(C.set == "pattern alone") & (C.day < L3.WINDOW_FROM)]
    by = {}
    for r in C.sort_values(["day", "b_in"]).to_dict("records"):
        by.setdefault(r["day"], []).append(dict(side=r["side"], ret=float(r["ret"]), i_in=int(r["b_in"]) * 60, i_out=int(r["b_out"]) * 60))
    for y in sorted({d[:4] for d in by}):
        show(P, y, {d: v for d, v in by.items() if d[:4] == y}, W)
    show(P, "all four years", by, W)
    open(os.path.join(OUT, "pub4.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
