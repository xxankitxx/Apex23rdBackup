"""1 Dec (late night): the bench on REAL option prices. The broker database now holds real weekly option minute bars
from 14 Nov 2024 to 13 Nov 2026; the cache had only the first 145 sessions. Rebuilt here (the database is opened
read-only), then, on every non-expiry session with real bars before the recorded window:
  the leader's pattern (its four-year entries, re-walked on real option bars), with and without the same-side rule
  the noise-area breakout, with and without the same-side rule
  the same trades on the model option, to show how far the model is from real prices
Halves of the days.

    py -3.13 research/published/pub6.py [--rebuild]           -> research/published/out/pub6.txt"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pub1 as P1                                                         # noqa: E402
import pub2 as P2                                                         # noqa: E402
import lab1, h4                                                           # noqa: E402


def main():
    lines = []
    def P(s=""):
        print(s, flush=True); lines.append(s)
    if "--rebuild" in sys.argv:
        P(f"cache rebuilt: {lab1.build_cache()}")
    O = pd.read_parquet(os.path.join(P1.W, "h1", "opt.parquet"), columns=["day"])
    optdays = set(O.day); del O
    ALL = [D for D in h4.load() if D["day"] < P1.WINDOW]
    V, ctx = P1.variants(ALL); every = [v for v in V if v[0] == "N noise-area break, checked every minute"][0]
    C = pd.read_parquet(os.path.join(P1.W, "h1", "composite.parquet")); C = C[(C.set == "pattern alone") & (C.day < P1.WINDOW)]
    pat = {d: [(int(r.b_in) - 1, r.side, "pat") for r in g.itertuples()] for d, g in C.groupby("day")}
    R = {k: {} for k in ("pat_real", "pat_model", "noi_real", "noi_model")}
    ot = lab1._tab("opt"); groups = {d: g for d, g in ot.groupby("day")}
    for D in ALL:
        d = D["day"]
        if D["dte0"] or d not in optdays:
            continue
        x = ctx(D)
        if x is None:
            continue
        lab1._C["opt"] = groups[d]                                        # this day's bars only: load_day scans the table
        Dr = lab1.load_day(d, exp=D["expiry"], dte=D["dte"], vix=D["vix"], with_opt=True)
        if Dr["opt"] is None:
            continue
        sn = every[1](D, x); sp = pat.get(d, [])
        R["pat_real"][d] = lab1.run(Dr, sp, model=False); R["pat_model"][d] = lab1.run(D, sp, model=True)
        R["noi_real"][d] = lab1.run(Dr, sn, model=False); R["noi_model"][d] = lab1.run(D, sn, model=True)
    lab1._C["opt"] = ot
    days = sorted(R["pat_real"])
    P(f"{len(days)} non-expiry sessions with real option bars, {days[0]} to {days[-1]} (halves split at {days[len(days) // 2]})")
    for k, lab in (("pat_real", "the leader's pattern, REAL option bars"), ("pat_model", "the leader's pattern, model option"),
                   ("noi_real", "noise-area breakout, REAL option bars"), ("noi_model", "noise-area breakout, model option")):
        P2.line(P, lab, R[k])
        P2.line(P, lab + ", same-side rule", {d: P2.same_side(t) for d, t in R[k].items()})
    P2.line(P, "ONE ACCOUNT on real bars: pattern first, breakout fills (both same-side)",
            {d: P2.merge(P2.same_side(R["pat_real"][d]), P2.same_side(R["noi_real"][d])) for d in days})
    P("  by quarter, real option bars, same-side rule (pattern | breakout): day sums")
    q = lambda d: f"{d[:4]}Q{(int(d[5:7]) - 1) // 3 + 1}"
    for qq in sorted({q(d) for d in days}):
        dd = [d for d in days if q(d) == qq]
        a = sum(P2.dpct(P2.same_side(R["pat_real"][d])) for d in dd); b = sum(P2.dpct(P2.same_side(R["noi_real"][d])) for d in dd)
        P(f"    {qq}  {len(dd):3d} days   {a:+8.1f} | {b:+8.1f}")
    import pickle
    pickle.dump(R, open(os.path.join(P1.OUT, "pub6.pkl"), "wb"))
    open(os.path.join(P1.OUT, "pub6.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
