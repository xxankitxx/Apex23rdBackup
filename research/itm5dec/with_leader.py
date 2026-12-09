"""5 Dec: the ITM entry books of study.py in ONE account with the leader (fastlab trades of bench.pkl): one position,
all-in, each day from fresh capital; whichever trade starts while the account is flat is taken (the leader on a tie).
Each book's trades were found alone, so a trade the account skipped is simply dropped (the book is not re-armed).
Also: how many of the 60-point legs (legs.parquet) each account was in on the right side for a third of the points.
    py -3.13 research/itm5dec/with_leader.py"""
import os, pickle, sys
import numpy as np, pandas as pd
OUT = r"D:\ApexOptions\research\itm5dec\out"
R = pickle.load(open(os.path.join(OUT, "bench.pkl"), "rb"))
G = pd.read_parquet(os.path.join(OUT, "legs.parquet"))
F = {}
days = sorted(R); H = set(days[:len(days) // 2])
LEAD = "leader c20_9y"


def merge(day, names):
    c = sorted(((t["i"], 0 if n == LEAD else 1, n, t) for n in names for t in R[day][n]), key=lambda x: x[:2])
    out, free = [], -1
    for i, _p, n, t in c:
        if i >= free:
            out.append(dict(t, src=n)); free = t["i_out"] + 1
    return out


def caught(acct):
    n = pts = 0
    for g in G.itertuples():
        if g.day not in F:
            F[g.day] = np.load(os.path.join(OUT, f"feat_{g.day}.npz"))["fm"]
        fm = F[g.day]; got = 0.0
        for t in acct.get(g.day, []):
            a, b = max(g.i0, t["i"]), min(g.i1, t["i_out"])
            if b > a and (1 if t["side"] == "CE" else -1) == g.dir:
                got += (fm[b] - fm[a]) * g.dir
        if got >= g.pts / 3:
            n += 1; pts += g.pts
    return n, pts


print(f"{len(days)} days; {len(G)} legs of 60 points or more, {G.pts.sum():.0f} points")
print(f"{'account':40s} {'trades':>6s} {'losing':>6s} {'lost':>5s} {'sum':>8s} {'1st half':>9s} {'2nd half':>9s} {'up':>3s} {'down':>4s} {'worst day':>9s} {'legs in':>7s} {'lead tr':>7s} {'lead sum':>8s}")
for names in ([LEAD], ["E1 triple"], [LEAD, "E1 triple"], [LEAD, "E4 itm_score >= 3"], [LEAD, "E5 itm_avwap"], [LEAD, "E6 itm_vwap + fut_vwap"], [LEAD, "E3 triple + near 5-day"]):
    A = {d: merge(d, names) for d in days}
    dp = {}
    for d, tr in A.items():
        c = 1.0
        for t in tr:
            c *= 1 + t["ret"] / 100
        dp[d] = 100 * (c - 1)
    T = [t for d in days for t in A[d]]
    lt = [t for t in T if t["src"] == LEAD]
    n, _ = caught(A)
    print(f"{' + '.join(names):40s} {len(T):6d} {sum(t['ret'] <= 0 for t in T):6d} {100 * np.mean([t['ret'] <= 0 for t in T]):4.0f}% {sum(dp.values()):+8.1f} "
          f"{sum(v for d, v in dp.items() if d in H):+9.1f} {sum(v for d, v in dp.items() if d not in H):+9.1f} {sum(v > 0 for v in dp.values()):3d} {sum(v < 0 for v in dp.values()):4d} {min(dp.values()):+9.1f} {n:7d} {len(lt):7d} {sum(t['ret'] for t in lt):+8.1f}")
# the days: leader against leader + E1
A1 = {d: merge(d, [LEAD]) for d in days}; A2 = {d: merge(d, [LEAD, "E1 triple"]) for d in days}
pc = lambda tr: 100 * (np.prod([1 + t["ret"] / 100 for t in tr]) - 1) if tr else 0.0
print("\nday by day: leader alone | leader + E1 triple")
for d in days:
    print(f"  {d}  {pc(A1[d]):+7.1f} ({len(A1[d])})   {pc(A2[d]):+7.1f} ({len(A2[d])})")
