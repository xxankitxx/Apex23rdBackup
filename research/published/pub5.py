"""1 Dec (late night): CORRECTION of pub3.py. The four-year bench's "vix" is not India VIX: h4.build() makes it from
the last 20 sessions' close-to-close movement times a constant, and the model option is priced from the same number.
So pub3's "options cheap" third compared two measures of past movement and partly graded the model against itself.
Here the same test with the REAL India VIX (1-minute history in the broker database, read-only): its value at
09:16 on the day, against the middle daily range of the last 14 sessions. Thirds by the found years' cut points.
Samples: four years (model option: its PRICE is still the model's), the per-second year, and the 48 expiry days
on real option seconds.

    py -3.13 research/published/pub5.py            -> research/published/out/pub5.txt"""
import os
import sqlite3
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(r"D:\ApexOptions", "research", "losers"))
import pub1 as P1                                                         # noqa: E402
import pub2 as P2                                                         # noqa: E402
import loop3 as L3                                                        # noqa: E402

DB = "file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro"


def real_vix():
    p = os.path.join(P1.OUT, "vix_open.parquet")
    if os.path.exists(p):
        return pd.read_parquet(p).set_index("day").v.to_dict()
    con = sqlite3.connect(DB, uri=True)
    v = pd.read_sql_query("select ts, c from bars where kind='vix' and interval='1minute' and substr(ts, 12, 5) between '09:15' and '09:20'", con)
    con.close()
    v["day"] = v.ts.str[:10]
    o = v.sort_values("ts").groupby("day").c.apply(lambda s: float(s.iloc[min(1, len(s) - 1)]))
    o.rename("v").reset_index().to_parquet(p)
    return o.to_dict()


def ratios():
    F = pd.read_parquet(os.path.join(P1.W, "h1", "fut.parquet"))
    F = F[F.expiry == F.groupby("day").expiry.transform("min")]
    dr = {d: float((g.h.max() - g.l.min()) / g.c.iloc[-1]) for d, g in F.groupby("day") if len(g) >= 300}
    V = real_vix(); order = sorted(dr); out = {}
    for i, d in enumerate(order):
        if i >= 14 and d in V and V[d] > 0:
            out[d] = (V[d] / 100.0 / np.sqrt(252.0)) / float(np.median([dr[x] for x in order[i - 14: i]]))
    return out, V


def thirds(P, name, tr, R, cuts=None, split=P1.SPLIT):
    T = pd.DataFrame([dict(day=t["day"], ret=t["ret"], r=R[t["day"]]) for t in tr if t["day"] in R])
    A, B = (T[T.day < split], T[T.day >= split]) if split else (T, T.iloc[0:0])
    if cuts is None:
        cuts = tuple(A.r.quantile([1 / 3, 2 / 3]))
    P(f"  {name}: thirds cut at {cuts[0]:.2f} and {cuts[1]:.2f}")
    for lab, f in (("options cheap", lambda x: x.r <= cuts[0]), ("middle", lambda x: (x.r > cuts[0]) & (x.r <= cuts[1])), ("options dear", lambda x: x.r > cuts[1])):
        def blk(y):
            if not len(y):
                return "   0 trades"
            ds = y.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r / 100) - 1))
            return f"{y.day.nunique():3d} days {len(y):4d} trades {100 * (y.ret <= 0).mean():3.0f} % losing, mean {y.ret.mean():+5.2f}, day sum {ds.sum():+8.1f}"
        a, b = A[f(A)], B[f(B)]
        P(f"    {lab:14s} {blk(a)}" + (f" | judged: {blk(b)}" if split else ""))
    return cuts


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    R, V = ratios()
    P(f"real India VIX at 09:16 on {len(V)} days ({min(V)} to {max(V)}); ratio on {len(R)} days, middle {np.median(list(R.values())):.2f}")
    C = pd.read_parquet(os.path.join(P1.W, "h1", "composite.parquet")); C = C[(C.set == "pattern alone") & (C.day < P1.WINDOW)]
    pat = [dict(day=d, ret=t["ret"]) for d, g in C.groupby("day") for t in P2.same_side(g.to_dict("records"))]
    N = pd.read_parquet(os.path.join(P1.OUT, "pub1.parquet")); N = N[N.variant == "N noise-area break, checked every minute"]
    P(""); P("FOUR YEARS (found before 2025 | judged after)")
    cuts = thirds(P, "the leader's pattern, same-side rule", pat, R)
    thirds(P, "the noise-area breakout", N[["day", "ret"]].to_dict("records"), R, cuts)
    P(""); P("PER-SECOND YEAR, same-side rule, the same cut points (all days of each set)")
    for k, by in L3.year_sets().items():
        tr = [dict(day=d, ret=t["ret"]) for d, rows in by.items() for t in L3.filt(rows, L3.r_live)]
        thirds(P, k, tr, R, cuts, split=None)
    open(os.path.join(P1.OUT, "pub5.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
