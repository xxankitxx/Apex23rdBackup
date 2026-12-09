"""7 Dec, owner: see the event, wait 2 minutes, buy (at the ask then) only if the option's ask never fell more than
3 rupees below the ask at the trigger. Neighbours (1/2/3 minutes, 2/3/4 rupees) shown to see if the result is steady.
Outcome from the buy: +10 % before -10 % on the bid, bid 30 minutes later. Same on no-reason trades. In-sample."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import load, OUT
from study import episodes
HOLD, LAST = 1800, 22380
F = pd.read_parquet(os.path.join(OUT, "findings.parquet"))
v = F[F.src == "visit"]
ep = pd.concat([episodes(v[v.side == s], v[v.side == s].held) for s in ("CE", "PE")]).assign(grp="event")
K0 = ["day", "m", "side", "strike", "grp", "dte0"]
todo = pd.concat([ep[K0], F[F.src == "base"].assign(grp="base")[K0]])
def lab(bid, j, c, fi, px):
    b = bid[fi + 1:min(fi + HOLD, LAST) + 1, j, c]
    if len(b) < 60 or not (np.isfinite(px) and px > 1): return None
    x = b / px - 1.0; up, dn = np.flatnonzero(x >= 0.10), np.flatnonzero(x <= -0.10)
    tu, td = (up[0] if len(up) else 10 ** 9), (dn[0] if len(dn) else 10 ** 9); fin = x[np.isfinite(x)]
    if not len(fin): return None
    return dict(w10=np.nan if tu == td else float(tu < td), ret30=100 * fin[-1], pts=fin[-1] * px)
rows = []
for day, g in todo.groupby("day"):
    L = load(day)
    if L is None: continue
    D, spot, bid, ask, M = L; K = list(np.asarray(D["K"], float))
    for r in g.itertuples():
        j, c, i0 = K.index(float(r.strike)), (0 if r.side == "CE" else 1), int(r.m) * 60 + 60
        e = ask[i0, j, c]
        if not (np.isfinite(e) and e > 1): continue
        base = dict(day=day, m=r.m, side=r.side, grp=r.grp, dte0=r.dte0, e=e)
        l0 = lab(bid, j, c, i0, e)
        if l0: rows.append(dict(base, wait=0, d=0, ok=True, **l0))
        for wait in (1, 2, 3):
            fi = i0 + wait * 60
            if fi >= LAST: continue
            a = ask[i0 + 1:fi + 1, j, c]; px = ask[fi, j, c]; lw = lab(bid, j, c, fi, px)
            if lw is None or not np.isfinite(a).any(): continue
            for d in (2, 3, 4):
                rows.append(dict(base, wait=wait, d=d, ok=bool(np.nanmin(a) >= e - d), paid=px - e, **lw))
R = pd.DataFrame(rows); R.to_parquet(os.path.join(OUT, "confirm.parquet"))
days = sorted(R.day.unique()); half = days[len(days) // 2]
def line(f):
    a, b = f[f.day < half], f[f.day >= half]
    return (f"n={len(f):4d}  lost {100*(f.w10==0).mean():5.1f}%  won {100*(f.w10==1).mean():5.1f}%  30-min {f.ret30.mean():+6.1f}% ({f.pts.mean():+5.2f} pts)  sum {f.ret30.sum():+6.0f}%"
            f"  | halves won {100*(a.w10==1).mean():3.0f}% of {len(a)} / {100*(b.w10==1).mean():3.0f}% of {len(b)}")
Ls = []
for side, nm in (("CE", "calls"), ("PE", "puts")):
    for grp, gn in (("event", "premium held up"), ("base", "no reason, every 10th minute")):
        for dn, sel in (("all days", None), ("non-expiry days", False)):
            X = R[(R.side == side) & (R.grp == grp)]
            if sel is not None: X = X[X.dte0 == sel]
            Ls.append(f"\n===== {nm}, {gn}: {dn} =====")
            Ls.append("  at the ask at the trigger                 " + line(X[X.wait == 0]))
            for wait in (1, 2, 3):
                A = X[(X.wait == wait) & (X.d == 3)]
                Ls.append(f"  wait {wait} min, buy all                       " + line(A) + f"  paid {A.paid.mean():+.2f} vs trigger")
                for d in (2, 3, 4):
                    A = X[(X.wait == wait) & (X.d == d)]; y, n = A[A.ok], A[~A.ok]
                    Ls.append(f"  wait {wait} min, never fell {d}+ : BUY   ({100*len(y)/max(len(A),1):3.0f}%)  " + line(y) + f"  paid {y.paid.mean():+.2f}")
                    Ls.append(f"                  fell {d}+       : skip          " + line(n))
txt = "\n".join(Ls); open(os.path.join(OUT, "confirm.txt"), "w", encoding="utf-8").write(txt); print(txt)
