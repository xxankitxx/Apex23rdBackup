import pickle, os, numpy as np, fplab as L
def load(k): return pickle.load(open(f"out/trades_{k}.pkl","rb"))
def split(tr):
    R=[t for t in tr if t["kind"]=="real"]
    H=[t for t in tr if t["kind"]=="hist" and t["day"]<"2026-10-17"]
    H1=[t for t in H if t["day"]<"2025-11-01"]; H2=[t for t in H if t["day"]>="2025-11-01"]
    return dict(H1=H1,H2=H2,R=R)
pols=["B0","V075","V100","V125","U100","U125","S100","T15","T45","F15","F20"]
print("policy  split   n  mean%  win%  losers bigL  sum   day_sum  up/dn  worst  T/S/time")
for k in pols:
    for s,tr in split(load(k)).items():
        m=L.summary(tr)
        print(f"{k:5s} {s:3s} {m['n']:4d} {m['mean']:6.2f} {m['win']:5.1f} {m['losers']:4d} {m['big_losers']:4d} {m['sum']:7.1f} {m['day_sum']:8.1f} {m['days_up']:3d}/{m['days_dn']:<3d} {m['worst_day']:6.1f}  {m['tgt']}/{m['stp']}/{m['tim']}")
    print()
