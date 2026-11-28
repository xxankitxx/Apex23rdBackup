"""S7: where the lead's result comes from (family x split x day type), its concentration, and month by month,
from the s6 trade files. Descriptive only (no new rule)."""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

HERE = os.path.dirname(os.path.abspath(__file__))
A = pd.concat([pd.read_parquet(p) for p in glob.glob(os.path.join(HERE, "s6_trades_*.parquet"))], ignore_index=True)
A["typ"] = np.where(A.dte == 0, "expiry", "normal")
pd.set_option("display.width", 250)
for v in ("switch05", "w60", "spec", "champ_inpass"):
    x = A[A.variant == v]
    print(f"\n== {v}: per family (sum of returns, not compounded)")
    print(x.pivot_table(index=["typ", "tag"], columns="split", values="ret", aggfunc=["count", "mean", "sum"]).round(1).to_string())
x = A[A.variant == "switch05"].copy()
x["mon"] = x.day.str[:7]
dd = x.groupby(["split", "mon", "day"]).ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reset_index()
print("\n== switch05 month by month (sum of day results, days with trades)")
print(dd.groupby(["split", "mon"]).ret.agg(["count", "sum"]).round(1).to_string())
C = arena.champion_trades()
_ci = A[(A.variant == "champ_inpass") & (A.split != "found")]
C = pd.concat([C[C.day.isin(set(arena.sessions("found")))], _ci[[k for k in C.columns if k in _ci.columns]]], ignore_index=True) if len(_ci) else C
C["mon"] = C.day.str[:7]
cd = C.groupby(["mon", "day"]).ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).groupby("mon").sum().round(1)
print("\nchampion month by month\n", cd.to_string())
for sp in ("found", "judged", "window"):
    y = x[x.split == sp].sort_values("ret", ascending=False)
    if not len(y):
        continue
    print(f"\n{sp}: top-5 trades {y.ret.head(5).round(1).tolist()} sum {y.ret.sum():.1f} without top-5 {y.ret.iloc[5:].sum():.1f}")

print("\n== test 3 view: the champion UNRESTRICTED (all its trades, first on a tie) pooled with each finalist's account")
rows = []
for v in ("switch05", "w60", "spec"):
    for sp in ("found", "judged", "window"):
        T = A[(A.variant == v) & (A.split == sp)]
        if not len(T):
            continue
        for typ in ("normal", "expiry"):
            dd = [d for d in arena.sessions(sp) if d in arena.lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
                  and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
            CI = A[(A.variant == "champ_inpass") & (A.split == sp)]
            Cs = CI if len(CI) else C
            Ct = Cs[Cs.day.isin(dd)][[k for k in C.columns if k in Cs.columns]]; Tt = T[T.day.isin(dd)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            sc, sb, si = arena.stats(Ct, dd), arena.stats(both, dd), arena.stats(Tt, dd)
            rows.append(dict(v=v, split=sp, typ=typ, days=len(dd), acct=si.get("day_sum"), acct_tr=si.get("per_day"), champ=sc.get("day_sum"),
                             champ_tr=sc.get("per_day"), champ_win=sc.get("winners"), pooled=sb.get("day_sum"), pooled_tr=sb.get("per_day"),
                             pooled_win=sb.get("winners"), pooled_t=sb.get("t"), pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1)))
print(pd.DataFrame(rows).to_string(index=False))
