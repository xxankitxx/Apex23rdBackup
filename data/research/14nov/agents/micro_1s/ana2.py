"""micro_1s ana2 (found only): does any one-second feature predict the FUTURE's next 5 / 15 / 30 minutes (em units)?
Within-day rank ICs are biased toward 'fade' for any feature built from the day's own path (the day's forward moves
sum to a fixed number), so the statistic here is the TRADEABLE one: mean of sign(x) * forward move over the rows
with |x| in its top tail, no per-day demeaning, t clustered by day; both halves of the found split."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import sim
T = sim.grid().copy()
g = T.groupby("day").fs
for h in (5, 15, 30):
    T[f"F{h}"] = 100 * (g.shift(-h) - T.fs) / T.em          # % of a day-sigma
days = sorted(T.day.unique()); half = set(days[: len(days) // 2])
T["half"] = np.where(T.day.isin(half), 1, 2)
T["netpush"] = (T.nh300 - T.nl300) / (T.nh300 + T.nl300 + 1)
T["nts"] = T.nhs300 - T.nls300
SIGNED = ["v15", "v30", "v60", "v120", "v300", "zl60", "zl300", "acc60", "nhl300", "nhl900", "netpush", "nts", "bars", "m20", "m60"]
UNS = ["rvr", "rvr300", "jmp300", "vr30", "er1s300", "act60", "rv60"]


def st(df, s, y):
    v = (np.sign(s) * df[y])
    ok = v.notna() & (s != 0)
    dm = v[ok].groupby(df.day[ok]).mean()
    if len(dm) < 5:
        return np.nan, np.nan, 0
    return dm.mean(), dm.mean() / (dm.std() / np.sqrt(len(dm))), int(ok.sum())


for typ, ex in (("NORMAL", 0), ("EXPIRY", 1)):
    df = T[T.exp == ex]
    print(f"\n==== {typ}: mean sign(x) * forward move (% day-sigma), day-clustered t; |x| in the top 10 % / top 3 %; H1 / H2 halves")
    for x in SIGNED:
        a = df[x].abs()
        for q in (0.9, 0.97):
            th = a.quantile(q); sub = df[a >= th]
            line = f"{x:>8} top{100 * (1 - q):3.0f}% n {len(sub):5} "
            for h in (5, 15, 30):
                m, t, n = st(sub, sub[x], f"F{h}")
                m1, _, _ = st(sub[sub.half == 1], sub[sub.half == 1][x], f"F{h}")
                m2, _, _ = st(sub[sub.half == 2], sub[sub.half == 2][x], f"F{h}")
                line += f"| F{h} {m:+5.1f} ({t:+4.1f}) {m1:+5.1f} {m2:+5.1f} "
            print(line)
    print("\n  interactions: v300 (top 20 % |x|) momentum, within terciles of the unsigned feature, F15")
    a = df.v300.abs(); base = df[a >= a.quantile(0.8)]
    for x in UNS:
        q = df[x].quantile([1 / 3, 2 / 3]).to_numpy()
        parts = []
        for lo, hi in ((-np.inf, q[0]), (q[0], q[1]), (q[1], np.inf)):
            sub = base[(base[x] > lo) & (base[x] <= hi)]
            m, t, n = st(sub, sub.v300, "F15")
            m1, _, _ = st(sub[sub.half == 1], sub[sub.half == 1].v300, "F15")
            m2, _, _ = st(sub[sub.half == 2], sub[sub.half == 2].v300, "F15")
            parts.append(f"{m:+5.1f}({t:+4.1f}) [{m1:+5.1f} {m2:+5.1f}]")
        print(f"{x:>8}  " + "   ".join(parts))
