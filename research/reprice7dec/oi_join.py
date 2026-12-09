"""7 Dec, owner: were the entry tests (at the trigger, 2/3/4 rupees lower, wait 2 minutes) taken with open-interest
support? Joins the owner's definition (call: put OI up AND call OI down over 15 min on the 7 nearest strikes; put the
mirror) to limit.parquet and confirm.parquet. In-sample, 33 tapes."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import OUT
from apex import fastlab as FL
from apex.engine import revisit as RV
import pcr as P
C = pd.read_parquet(os.path.join(OUT, "confirm.parquet")); Lm = pd.read_parquet(os.path.join(OUT, "limit.parquet"))
F = pd.read_parquet(os.path.join(OUT, "findings.parquet"))
keys = C[["day", "m", "side", "grp"]].drop_duplicates()
rows = []
for day, g in keys.groupby("day"):
    K, O = P.oi_minutes(day)
    sp = FL._ffill0(np.load(os.path.join(OUT, f"spot_{day}.npz"))["spot"].astype(float))
    for r in g.itertuples():
        st = []
        for mm in (int(r.m), int(r.m) + 2):
            f = P.readings(K, O, mm, RV.minute_mean(sp, mm), r.side, 0.0) if mm < 375 else None
            if not f: st.append(None); continue
            sg = 1.0 if r.side == "CE" else -1.0; dp, dc = sg * f["dpe15"], sg * f["dce15"]
            st.append("sup" if dp > 0 and dc < 0 else "ag" if dp < 0 and dc > 0 else "mix")
        rows.append(dict(day=day, m=r.m, side=r.side, grp=r.grp, oi=st[0], oi2=st[1]))
S = pd.DataFrame(rows)
C = C.merge(S, on=["day", "m", "side", "grp"]); Lm = Lm.merge(S, on=["day", "m", "side", "grp"])
C = C[C.oi.notna()]; Lm = Lm[Lm.oi.notna()]
days = sorted(C.day.unique()); half = days[len(days) // 2]
def line(f):
    if not len(f): return "n=   0"
    a, b = f[f.day < half], f[f.day >= half]
    return (f"n={len(f):4d}  lost {100*(f.w10==0).mean():5.1f}%  won {100*(f.w10==1).mean():5.1f}%  30-min {f.ret30.mean():+6.1f}% ({f.pts.mean():+5.2f} pts)"
            f"  | halves won {100*(a.w10==1).mean():3.0f}% of {len(a)} / {100*(b.w10==1).mean():3.0f}% of {len(b)}")
NM = {"sup": "OI supports", "ag": "OI against ", "mix": "OI mixed   "}
Ls = []
for side, nm in (("CE", "calls"), ("PE", "puts")):
    for grp, gn in (("event", "premium held up"), ("base", "no reason, every 10th minute")):
        X = C[(C.side == side) & (C.grp == grp)]; Y = Lm[(Lm.side == side) & (Lm.grp == grp) & (Lm.wait == 15)]
        Ls.append(f"\n===== {nm}, {gn} (events after 09:45 only: open interest needs 30 minutes) =====")
        for k in ("sup", "mix", "ag"):
            Ls.append(f"--- {NM[k]}")
            Ls.append("  at the ask at the trigger             " + line(X[(X.wait == 0) & (X.oi == k)]))
            for d in (2, 3, 4):
                A = Y[(Y.d == d) & (Y.oi == k)]; f = A[A.filled]
                Ls.append(f"  {d} rupees lower: filled {len(f):3d} of {len(A):3d}     " + line(f))
            A = X[(X.wait == 2) & (X.d == 3) & (X.oi == k)]
            Ls.append("  wait 2 min, never fell 3+: BUY        " + line(A[A.ok]))
            Ls.append("              fell 3+: skip             " + line(A[~A.ok]))
            A2 = A[A.oi2 == "sup"] if k == "sup" else A.iloc[:0]
            if k == "sup": Ls.append("  wait 2 min, held AND OI still supports " + line(A2[A2.ok]))
            A = X[(X.wait == 2) & (X.d == 2) & (X.oi == k)]
            Ls.append("  wait 2 min, never fell 2+: BUY        " + line(A[A.ok]))
txt = "\n".join(Ls); open(os.path.join(OUT, "oi_join.txt"), "w", encoding="utf-8").write(txt); print(txt)
