import os, pandas as pd, numpy as np
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
T1 = pd.read_parquet(os.path.join(O, "setup1.parquet")); M = pd.read_parquet(os.path.join(O, "burst.parquet")); T2 = pd.read_parquet(os.path.join(O, "setup2.parquet"))
days = sorted(set(T2.day)); mid = days[len(days) // 2]
def s(x):
    n = len(x)
    if n == 0: return "n 0"
    return f"n {n:5d} days {x.day.nunique():3d} | +10 first {100*(x.r10=='W').mean():4.1f} -10 first {100*(x.r10=='L').mean():4.1f} | +20 first {100*(x.r20=='W').mean():4.1f} -10 {100*(x.r20=='L').mean():4.1f} | ret30 {x.ret30.mean():+5.2f}"
def halves(x): return f"[1st half: {100*(x[x.day<mid].r10=='W').mean():4.1f}/{100*(x[x.day<mid].r10=='L').mean():4.1f} n{len(x[x.day<mid])}; 2nd: {100*(x[x.day>=mid].r10=='W').mean():4.1f}/{100*(x[x.day>=mid].r10=='L').mean():4.1f} n{len(x[x.day>=mid])}]"
for ex, nm in ((False, "NOT expiry day"), (True, "EXPIRY day")):
    print(f"\n===== {nm} =====")
    U = T2[T2.expday == ex]; print("U  no reason, ATM every 15 min      ", s(U), halves(U))
    for r in ("call", "put"): print(f"U  {r:4s}                             ", s(U[U.right == r]))
    B = M[M.expday == ex]; print("M  plain burst (new high, 30% off low)", s(B), halves(B))
    A = T1[T1.expday == ex]
    for k in (0.9, 1.0, 1.1):
        x = A[A.k == k]; print(f"\nS1 k={k:.2f} all                       ", s(x), halves(x))
        for lab, q in (("same day", x[x.age == 0]), ("next day (fresh)", x[x.age == 1]), ("2-3 days old", x[x.age >= 2])):
            print(f"   {lab:17s}                 ", s(q), halves(q))
            for vl, w in (("vol < 2x", q[q.vol_x < 2]), ("vol 2-5x", q[(q.vol_x >= 2) & (q.vol_x < 5)]), ("vol 5x+", q[q.vol_x >= 5])):
                print(f"      {vl:9s}                      ", s(w))
        f = x[x.age == 1]
        for mny in ("ITM", "ATM", "OTM"): print(f"   fresh, {mny} at entry              ", s(f[f.money == mny]))
        for lab, w in (("fall 30-50%", f[f.fall < 0.5]), ("fall 50%+", f[f.fall >= 0.5]), ("fall within 60 min", f[f.fall_min <= 60]), ("fall over 60 min", f[f.fall_min > 60])): print(f"   fresh, {lab:18s}         ", s(w))
        for r in ("call", "put"): print(f"   fresh, {r:4s}                       ", s(f[f.right == r]))
    print("\nSETUP 2 (ATM purchases every 15 min; state of the OPPOSITE in-the-money option against its previous-day AVWAP)")
    for r in ("call", "put"):
        x = U[U.right == r]
        for lab, q in (("opposite BELOW its line  (rule allows)", x[x.opp == 0]), ("opposite ABOVE its line  (rule refuses)", x[x.opp == 1]), ("unknown / no previous-day bars", x[x.opp < 0]),
                       ("allowed AND own option above its line", x[(x.opp == 0) & (x.own == 1)]), ("refused AND own option below its line", x[(x.opp == 1) & (x.own == 0)])):
            print(f"  {r:4s} {lab:40s}", s(q), halves(q))
