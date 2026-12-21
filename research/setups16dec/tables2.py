import os, pandas as pd, numpy as np
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); T = pd.read_parquet(os.path.join(O, "s1b.parquet")); U = pd.read_parquet(os.path.join(O, "u_b.parquet"))
days = sorted(set(U.day)); mid = days[len(days) // 2]; T["open5"] = T.i < 5
def s(x):
    if not len(x): return "n 0"
    return f"n {len(x):5d} days {x.day.nunique():3d} | won {100*(x.r10=='W').mean():4.1f} lost {100*(x.r10=='L').mean():4.1f} | X1 {x.X1.mean():+5.2f} X2 {x.X2.mean():+5.2f} X3 {x.X3.mean():+5.2f} X4 {x.X4.mean():+5.2f} | up X1 {100*(x.X1>0).mean():3.0f}% | +15 touched {100*x.hit15.mean():3.0f}%"
print("days", len(days), "| day-after-expiry triggers now present:", int(T.after_exp.sum()), "on", T[T.after_exp].day.nunique(), "days")
print("no reason: all            ", s(U)); print("no reason: before 10:00   ", s(U[U.i < 45])); print("no reason: from 10:00     ", s(U[U.i >= 45])); print("no reason: not expiry day ", s(U[~U.expday])); print("no reason: expiry day     ", s(U[U.expday]))
for k in (0.8, 0.9, 1.0, 1.1):
    x = T[(T.k == k) & (T.age == 1)]; print(f"\nfresh k={k}: all            ", s(x))
    print("   vol 5x+                ", s(x[x.vol_x >= 5])); print("   vol 2-5x               ", s(x[(x.vol_x >= 2) & (x.vol_x < 5)])); print("   vol <2x                ", s(x[x.vol_x < 2]))
    print("   first 5 min, 5x+       ", s(x[x.open5 & (x.vol_x >= 5)])); print("   first 5 min, <5x       ", s(x[x.open5 & (x.vol_x < 5)])); print("   later, 5x+             ", s(x[~x.open5 & (x.vol_x >= 5)])); print("   later, <5x             ", s(x[~x.open5 & (x.vol_x < 5)]))
    y = x[x.open5 & (x.vol_x >= 5)]
    print("   first 5 min 5x+: 1st half", s(y[y.day < mid])); print("                    2nd half", s(y[y.day >= mid]))
    for yr in ("2024", "2025", "2026"): print(f"                    {yr}    ", s(y[y.day.str[:4] == yr]))
    print("        day after expiry    ", s(y[y.after_exp])); print("        expiry day          ", s(y[y.expday])); print("        other days          ", s(y[~y.after_exp & ~y.expday]))
    for m in ("ITM", "ATM", "OTM"): print(f"        {m}                 ", s(y[y.money == m]))
    for r in ("call", "put"): print(f"        {r:4s}                ", s(y[y.right == r]))
    one = y.sort_values(["day", "right", "i"]).groupby(["day", "right"]).head(1); print("        first per day+side  ", s(one))
    dd = y.groupby("day").X1.mean(); print("        days: X1 average up on", int((dd > 0).sum()), "of", len(dd), "| worst day", round(dd.min(), 1), "best", round(dd.max(), 1), "| median day", round(dd.median(), 2))
y = T[(T.k == 1.0) & (T.age == 1) & T.open5 & (T.vol_x >= 5)]; z = T[(T.k == 1.0) & (T.age == 1) & (T.vol_x >= 5)]
print("\nGREEKS at the trigger, thirds (fresh, top crossed, 5x+): first 5 min, then all hours")
for nm, q0 in (("open", y), ("all ", z)):
    for c in ("delta", "gamma", "d_delta", "gamma_x", "d_iv", "iv"):
        q = q0.dropna(subset=[c])
        if len(q) < 60: print(f"   {nm} {c:8s} too few ({len(q)})"); continue
        q = q.assign(b=pd.qcut(q[c], 3, labels=["low", "mid", "high"], duplicates="drop")); print(f"   {nm} {c:8s}", " | ".join(f"{b}: n {len(g)} won {100*(g.r10=='W').mean():3.0f} lost {100*(g.r10=='L').mean():3.0f} X1 {g.X1.mean():+5.1f} [{g[c].min():.3g}..{g[c].max():.3g}]" for b, g in q.groupby("b")))
a = T[(T.k == 0.8) & (T.age == 1)]
print("\nANTICIPATION: price reaches 0.8 x top (fresh). Does it go on to the top within 30 minutes?  all:", f"n {len(a)} reaches the top {100*a.top30.mean():.1f} %")
for lab, q in (("first 5 min", a[a.open5]), ("later", a[~a.open5]), ("vol 5x+", a[a.vol_x >= 5]), ("vol <2x", a[a.vol_x < 2])): print(f"   {lab:12s} n {len(q):4d} reaches the top {100*q.top30.mean():4.1f} % |", s(q))
for c in ("delta", "gamma", "d_delta", "gamma_x", "d_iv", "vol_x"):
    q = a.dropna(subset=[c]); q = q.assign(b=pd.qcut(q[c], 3, labels=["low", "mid", "high"], duplicates="drop"))
    print(f"   {c:8s}", " | ".join(f"{b}: n {len(g)} reaches top {100*g.top30.mean():3.0f}% won {100*(g.r10=='W').mean():3.0f} lost {100*(g.r10=='L').mean():3.0f} X1 {g.X1.mean():+5.1f}" for b, g in q.groupby("b")))
