import os, pandas as pd, numpy as np
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); import sys; MODE = sys.argv[1] if len(sys.argv) > 1 else "close"; T = pd.read_parquet(os.path.join(O, f"tape_s1_{MODE}.parquet")); U = pd.read_parquet(os.path.join(O, f"tape_u_{MODE}.parquet")); print("MODE", MODE)
days = sorted(set(U.day)); mid = days[len(days) // 2]; print("recorded days", len(days), days[0], days[-1], "| first half ends before", mid)
def s(x):
    if not len(x): return "n 0"
    return (f"n {len(x):4d} days {x.day.nunique():2d} | X0 won {100*(x.r10=='W').mean():4.1f} lost {100*(x.r10=='L').mean():4.1f} | owner X1 {x.X1.mean():+5.2f}% (up {100*(x.X1>0).mean():3.0f}%) trail X2 {x.X2.mean():+5.2f} "
            f"+15 X3 {x.X3.mean():+5.2f} +20 X4 {x.X4.mean():+5.2f} | spread {x.spread_pct.median():4.2f}% | touched +15: {100*x.hit15.mean():3.0f}%")
T["open5"] = T.s < 300; T["pre10"] = T.s < 2700
for ex, nm in ((False, "NOT expiry day"), (True, "EXPIRY day")):
    print(f"\n===== {nm} ====="); u = U[U.expday == ex]
    print("no reason, all day                 ", s(u)); print("no reason, before 10:00            ", s(u[u.s < 2700])); print("no reason, from 10:00              ", s(u[u.s >= 2700]))
    A = T[T.expday == ex]
    for k in (0.9, 1.0, 1.1):
        x = A[(A.k == k) & (A.age == 1)]; print(f"\nfresh k={k}  all                    ", s(x))
        print("   volume 5x+                      ", s(x[x.vol_x >= 5])); print("   volume under 5x                 ", s(x[x.vol_x < 5]))
        print("   first 5 min, volume 5x+         ", s(x[x.open5 & (x.vol_x >= 5)])); print("   first 5 min, any volume         ", s(x[x.open5]))
        print("   09:20-09:59, volume 5x+         ", s(x[~x.open5 & x.pre10 & (x.vol_x >= 5)])); print("   from 10:00, volume 5x+          ", s(x[~x.pre10 & (x.vol_x >= 5)])); print("   from 10:00, under 5x            ", s(x[~x.pre10 & (x.vol_x < 5)]))
        y = A[(A.k == k) & (A.age == 0)]; print(f"same day k={k} all                  ", s(y)); print("   volume 5x+                      ", s(y[y.vol_x >= 5]))
x = T[(T.k == 1.0) & (T.age == 1) & (T.vol_x >= 5)]
print("\n===== fresh, top crossed, volume 5x+, all days ====="); print("all                                ", s(x)); print("1st half                           ", s(x[x.day < mid])); print("2nd half                           ", s(x[x.day >= mid]))
print("day after expiry                   ", s(x[x.after_exp])); print("other days                         ", s(x[~x.after_exp]))
for m in ("ITM", "ATM", "OTM"): print(f"{m} at entry                       ", s(x[x.money == m]))
one = x.sort_values(["day", "right", "s"]).groupby(["day", "right"]).head(1); print("first one per day and side         ", s(one))
print("per day (first 5 min, 5x+): ", x[x.open5].groupby("day").agg(n=("X1", "size"), won=("r10", lambda r: (r == "W").sum()), lost=("r10", lambda r: (r == "L").sum()), X1=("X1", "mean")).round(1).to_dict("index"))
print("\n===== support from other books (fresh, k=1.0, all volumes, all days) ====="); z = T[(T.k == 1.0) & (T.age == 1)]
for lab, q in (("same-side entries last 5 min: 0", z[z.same_in5 == 0]), ("1-4", z[(z.same_in5 >= 1) & (z.same_in5 <= 4)]), ("5+", z[z.same_in5 >= 5]),
               ("same-side books holding: 0-4", z[z.same_open <= 4]), ("5-14", z[(z.same_open >= 5) & (z.same_open <= 14)]), ("15+", z[z.same_open >= 15]),
               ("more same than opposite entries", z[z.same_in5 > z.opp_in5]), ("more opposite than same", z[z.same_in5 < z.opp_in5]), ("equal (mostly none)", z[z.same_in5 == z.opp_in5])):
    print(f"{lab:34s} ", s(q))
print("  the same split on volume 5x+ only:")
for lab, q in (("5x+: same-side entries 5+", x[x.same_in5 >= 5]), ("5x+: same-side entries 0-4", x[x.same_in5 < 5]), ("5x+: more same than opposite", x[x.same_in5 > x.opp_in5]), ("5x+: not more same", x[x.same_in5 <= x.opp_in5])): print(f"{lab:34s} ", s(q))
print("\n===== Greeks at the trigger (fresh, k=1.0, all volumes), by thirds =====")
for c in ("delta", "gamma", "d_delta60", "gamma_x60", "d_delta300", "gamma_x300", "d_iv300", "iv"):
    if c not in z: continue
    q = z.dropna(subset=[c]); 
    if len(q) < 30: print(c, "too few", len(q)); continue
    q = q.assign(b=pd.qcut(q[c], 3, labels=["low", "mid", "high"], duplicates="drop"))
    print(f"{c:11s}", " | ".join(f"{b}: n {len(g)} won {100*(g.r10=='W').mean():4.1f} lost {100*(g.r10=='L').mean():4.1f} X1 {g.X1.mean():+5.2f}" for b, g in q.groupby("b")))
print("\nentry cost: ask against the last traded price at the trigger, median % (fresh k=1.0):", round(float((100 * (z.entry / z.ltp - 1)).median()), 2), "| first 5 min:", round(float((100 * (z[z.open5].entry / z[z.open5].ltp - 1)).median()), 2), "| spread first 5 min median", z[z.open5].spread_pct.median(), "90th pct", z[z.open5].spread_pct.quantile(.9))
