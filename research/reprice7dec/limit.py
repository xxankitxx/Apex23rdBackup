"""7 Dec, owner: instead of buying at the ask when the panel flags the growth, rest a buy order 2 / 3 / 4 rupees below
that ask. Filled only if the ask itself comes down to the order within WAIT minutes (pessimistic: a resting bid can
fill a little earlier). From the fill: +10 % before -10 % on the bid, and the bid 30 minutes later, as in study.py.
Same exercise on the no-reason trades (every 10th minute). In-sample, 33 tapes."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import load, OUT
from study import episodes
HOLD, LAST = 1800, 22380
F = pd.read_parquet(os.path.join(OUT, "findings.parquet"))
v = F[F.src == "visit"]
ep = pd.concat([episodes(v[v.side == s], v[v.side == s].held) for s in ("CE", "PE")]).assign(grp="event")
bs = F[F.src == "base"].assign(grp="base")
K0 = ["day", "m", "side", "strike", "grp", "dte0"]
todo = pd.concat([ep[K0], bs[K0]])
rows = []
for day, g in todo.groupby("day"):
    L = load(day)
    if L is None: continue
    D, spot, bid, ask, M = L; K = list(np.asarray(D["K"], float))
    for r in g.itertuples():
        j, c, i0 = K.index(float(r.strike)), (0 if r.side == "CE" else 1), int(r.m) * 60 + 60
        e = ask[i0, j, c]
        if not (np.isfinite(e) and e > 1): continue
        for wait in (5, 15):
            for d in (0, 2, 3, 4):
                lim = e - d; fi = i0
                if d:
                    a = ask[i0 + 1:min(i0 + wait * 60, LAST) + 1, j, c]
                    hit = np.flatnonzero(a <= lim)
                    fi = i0 + 1 + hit[0] if len(hit) else None
                row = dict(day=day, m=r.m, side=r.side, grp=r.grp, dte0=r.dte0, e=e, wait=wait, d=d, filled=fi is not None)
                if fi is not None and lim > 1:
                    b = bid[fi + 1:min(fi + HOLD, LAST) + 1, j, c]; x = b / lim - 1.0
                    if len(b) >= 60:
                        up, dn = np.flatnonzero(x >= 0.10), np.flatnonzero(x <= -0.10)
                        tu, td = (up[0] if len(up) else 10 ** 9), (dn[0] if len(dn) else 10 ** 9)
                        fin = x[np.isfinite(x)]
                        row.update(w10=np.nan if tu == td else float(tu < td), ret30=100 * fin[-1] if len(fin) else np.nan,
                                   pts=(fin[-1] * lim) if len(fin) else np.nan, delay=(fi - i0) / 60.0)
                    else:
                        row["filled"] = False
                rows.append(row)
R = pd.DataFrame(rows); R.to_parquet(os.path.join(OUT, "limit.parquet"))
days = sorted(R.day.unique()); half = days[len(days) // 2]
Ls = []
def block(name, X):
    Ls.append(f"\n===== {name} =====")
    for wait in (5, 15):
        Ls.append(f"-- order rests up to {wait} minutes")
        mk = X[(X.wait == wait) & (X.d == 0)].set_index(["day", "m", "side"])
        for d in (0, 2, 3, 4):
            A = X[(X.wait == wait) & (X.d == d)]; f = A[A.filled]
            if d == 0:
                Ls.append(f"  at the ask      all {len(A):4d} bought           lost {100*(f.w10==0).mean():5.1f}%  won {100*(f.w10==1).mean():5.1f}%  30-min {f.ret30.mean():+6.1f}% ({f.pts.mean():+5.2f} pts)  | sum over all events {f.ret30.sum():+7.0f}% {f.pts.sum():+7.0f} pts")
                continue
            u = A[~A.filled].set_index(["day", "m", "side"]); mu = mk.loc[mk.index.intersection(u.index)]
            a, b = f[f.day < half], f[f.day >= half]
            Ls.append(f"  {d} rupees lower  filled {len(f):4d} of {len(A):4d} ({100*len(f)/max(len(A),1):3.0f}%) after {f.delay.median():4.1f} min  lost {100*(f.w10==0).mean():5.1f}%  won {100*(f.w10==1).mean():5.1f}%  30-min {f.ret30.mean():+6.1f}% ({f.pts.mean():+5.2f} pts)  | sum {f.ret30.sum():+7.0f}% {f.pts.sum():+7.0f} pts  | halves won {100*(a.w10==1).mean():3.0f}% of {len(a)} / {100*(b.w10==1).mean():3.0f}% of {len(b)}")
            Ls.append(f"                  never filled {len(u):4d}: at the ask these lost {100*(mu.w10==0).mean():5.1f}%  won {100*(mu.w10==1).mean():5.1f}%  30-min {mu.ret30.mean():+6.1f}% ({mu.pts.mean():+5.2f} pts)")
for side, nm in (("CE", "calls"), ("PE", "puts")):
    for grp, gn in (("event", "premium held up"), ("base", "no reason, every 10th minute")):
        X = R[(R.side == side) & (R.grp == grp)]
        block(f"{nm}, {gn}: all days", X)
        block(f"{nm}, {gn}: non-expiry days", X[~X.dte0])
txt = "\n".join(Ls); open(os.path.join(OUT, "limit.txt"), "w", encoding="utf-8").write(txt); print(txt)
