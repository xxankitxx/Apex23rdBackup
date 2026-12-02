"""1 Dec (late night): volatility timing, the commonest finding in the options literature (option buyers pay more
than the movement they get, on average; the gap between implied and realised volatility varies day to day).
Is a BUYER better off on days when options are CHEAP against recent movement?
  ratio = India VIX's implied one-day move / the middle daily range of the last 14 sessions (both known at the open)
Four years, non-expiry days; the leader's pattern (same-side rule on) and the noise-area breakout; days cut into
thirds of the ratio by the FOUND years' cut points; found before 2025, judged after. Also yesterday's range alone
and the VIX level alone.

    py -3.13 research/published/pub3.py            -> research/published/out/pub3.txt"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pub1 as P1                                                         # noqa: E402
import pub2 as P2                                                         # noqa: E402
import h4                                                                 # noqa: E402


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    ALL = [D for D in h4.load() if D["day"] < P1.WINDOW]
    day = {}
    for i, D in enumerate(ALL):
        if i < 14:
            continue
        prev = ALL[i - 14: i]
        rng = float(np.median([(p["h"].max() - p["l"].min()) / p["c"][-1] for p in prev]))
        vix = float(D["vix"])
        vchg = vix / float(np.median([p["vix"] for p in prev])) - 1.0
        day[D["day"]] = dict(ratio=(vix / 100.0 / np.sqrt(252.0)) / rng, vix=vix, vchg=vchg,
                             yrng=(prev[-1]["h"].max() - prev[-1]["l"].min()) / prev[-1]["c"][-1] / rng)
    C = pd.read_parquet(os.path.join(P1.W, "h1", "composite.parquet")); C = C[(C.set == "pattern alone") & (C.day < P1.WINDOW)]
    pat = [dict(day=d, ret=t["ret"]) for d, g in C.groupby("day") for t in P2.same_side(g.to_dict("records"))]
    N = pd.read_parquet(os.path.join(P1.OUT, "pub1.parquet")); N = N[N.variant == "N noise-area break, checked every minute"]
    noi = N[["day", "ret"]].to_dict("records")
    for nm, tr in (("the leader's pattern, same-side rule", pat), ("the noise-area breakout", noi)):
        T = pd.DataFrame([dict(t, **day[t["day"]]) for t in tr if t["day"] in day])
        A, B = T[T.day < P1.SPLIT], T[T.day >= P1.SPLIT]
        P(""); P(f"{nm}: found {len(A)} trades (mean {A.ret.mean():+.2f} %), judged {len(B)} trades (mean {B.ret.mean():+.2f} %)")
        for k, lab in (("ratio", "options cheap or dear against recent movement (VIX's implied day move / usual range)"),
                       ("vix", "the VIX level"), ("vchg", "VIX against its 14-day middle"), ("yrng", "yesterday's range against the usual")):
            q1, q2 = A[k].quantile([1 / 3, 2 / 3])
            P(f"  {lab}: thirds cut at {q1:.2f} and {q2:.2f}")
            for name, f in (("lowest third", lambda x: x[k] <= q1), ("middle third", lambda x: (x[k] > q1) & (x[k] <= q2)), ("highest third", lambda x: x[k] > q2)):
                a, b = A[f(A)].ret, B[f(B)].ret
                P(f"    {name:14s} found: {len(a):4d} trades {100 * (a > 0).mean():3.0f} % won {a.mean():+6.2f} | judged: {len(b):4d} trades {100 * (b > 0).mean() if len(b) else 0:3.0f} % won {b.mean() if len(b) else 0:+6.2f}"
                  + ("   <== below zero in both" if len(a) >= 100 and len(b) >= 50 and a.mean() < 0 and b.mean() < 0 else "")
                  + ("   <== above +1 % in both" if len(a) >= 100 and len(b) >= 50 and a.mean() > 1 and b.mean() > 1 else ""))
    open(os.path.join(P1.OUT, "pub3.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
