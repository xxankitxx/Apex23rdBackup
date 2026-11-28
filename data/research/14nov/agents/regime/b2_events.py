"""B2: option-level event study on the found split (no position constraint): for each stretch event (a W-minute move
of z day-sigmas, first per side per W minutes) the arena return of the FOLLOW contract and of the FADE contract at that
minute, by the regime state at that minute. Tells which family pays in which regime before any rule is simulated."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import rlab

L = rlab.Lab("found")
rows = []
for d, typ in L.days.items():
    if d not in L.C:
        continue
    c, em, F, A = L.close[d], L.em[d], L.F[d], L.C[d]
    for W, z in ((10, 0.2), (20, 0.3), (20, 0.6), (60, 0.5), (60, 0.7)):
        last = {1: -999, -1: -999}
        for m in range(max(W, 20), 345):
            mv = c[m] - c[m - W]
            if abs(mv) < z * em:
                continue
            s = int(np.sign(mv))
            if m - last[s] < W:
                continue
            last[s] = m
            jf = 0 if s > 0 else 1
            rows.append(dict(day=d, typ=typ, W=W, z=z, m=m, s=s, fol=A["ret_a"][m, jf], fad=A["ret_a"][m, 1 - jf],
                             fol_b=A["ret_b"][m, jf], fad_b=A["ret_b"][m, 1 - jf], dayw=np.sign(c[m] - c[0]) == s,
                             **{k: F[k][m] for k in F}))
E = pd.DataFrame(rows)
E.to_parquet(os.path.join(rlab.HERE, "events_found.parquet"))


def summ(g, col):
    d = g.groupby("day")[col].sum()
    t = d.mean() / (d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 and d.std() > 0 else np.nan
    return f"{g[col].mean():+5.2f}({t:+.1f},{len(g)})"


CUT = dict(vr5=(0.804, 0.985), h=(0.427, 0.489), h90=(0.394, 0.472), er=(0.048, 0.109), ac=(-0.070, 0.012), hmm=(0.3, 0.7))
for typ in ("normal", "expiry"):
    for (W, z), g0 in E[E.typ == typ].groupby(["W", "z"]):
        print(f"\n== {typ} S{W} z{z}: ALL follow {summ(g0, 'fol')} fade {summ(g0, 'fad')} | with-day-trend follow "
              f"{summ(g0[g0.dayw], 'fol')} fade {summ(g0[g0.dayw], 'fad')} | against-day follow {summ(g0[~g0.dayw], 'fol')} fade {summ(g0[~g0.dayw], 'fad')}")
        for f, (a, b) in CUT.items():
            parts = []
            for k, g in enumerate([g0[g0[f] < a], g0[(g0[f] >= a) & (g0[f] < b)], g0[g0[f] >= b]]):
                parts.append(f"t{k} fol {summ(g, 'fol')} fad {summ(g, 'fad')}")
            print(f"   {f:5s} " + " | ".join(parts))
