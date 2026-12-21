import os, sys, pandas as pd, numpy as np
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
def s(x):
    if not len(x): return "n 0"
    return f"n {len(x):4d} days {x.day.nunique():2d} | won {100*(x.r10=='W').mean():4.1f} lost {100*(x.r10=='L').mean():4.1f} | X1 {x.X1.mean():+6.2f} X2 {x.X2.mean():+6.2f} X3 {x.X3.mean():+6.2f} X4 {x.X4.mean():+6.2f} | up X1 {100*(x.X1>0).mean():3.0f}% | +15 touched {100*x.hit15.mean():3.0f}%"
for MODE in ("close", "tick"):
    T = pd.read_parquet(os.path.join(O, f"tape_s1_{MODE}.parquet")); U = pd.read_parquet(os.path.join(O, f"tape_u_{MODE}.parquet")); days = sorted(set(U.day)); mid = days[len(days) // 2]
    T["open5"] = T.s < 300; print(f"\n################ MODE {MODE} (all days; expiry days: {U[U.expday].day.nunique()}) ################")
    print("no reason: all        ", s(U)); print("no reason: before 10  ", s(U[U.s < 2700])); print("no reason: not expiry ", s(U[~U.expday]))
    for k in (0.9, 1.0, 1.1):
        x = T[(T.k == k) & (T.age == 1)]; print(f"fresh k={k}: all       ", s(x)); print("   vol 5x+            ", s(x[x.vol_x >= 5])); print("   vol 2-5x           ", s(x[(x.vol_x >= 2) & (x.vol_x < 5)])); print("   vol <2x            ", s(x[x.vol_x < 2]))
        print("   first 5 min, 5x+   ", s(x[x.open5 & (x.vol_x >= 5)])); print("   first 5 min, <5x   ", s(x[x.open5 & (x.vol_x < 5)])); print("   later, 5x+         ", s(x[~x.open5 & (x.vol_x >= 5)])); print("   later, <5x         ", s(x[~x.open5 & (x.vol_x < 5)]))
    x = T[(T.k == 1.0) & (T.age == 1) & (T.vol_x >= 5)]
    print("k=1.0 fresh 5x+: 1st half", s(x[x.day < mid])); print("                 2nd half", s(x[x.day >= mid])); print("        day after expiry ", s(x[x.after_exp])); print("        not expiry day   ", s(x[~x.expday]))
    for m in ("ITM", "ATM", "OTM"): print(f"        {m}              ", s(x[x.money == m]))
    one = x.sort_values(["day", "right", "s"]).groupby(["day", "right"]).head(1); print("        first per day+side", s(one))
    atm = x.assign(d=(x.strike - x.H * 0).abs()); 
    print("   per day:", {d: (len(g), int((g.r10 == 'W').sum()), int((g.r10 == 'L').sum()), round(g.X1.mean(), 1)) for d, g in x.groupby("day")})
    if MODE == "close":
        z = T[(T.k == 1.0) & (T.age == 1)]
        print("SUPPORT (fresh k=1.0, all volumes)")
        for lab, q in (("same-side entries last 5 min: 0", z[z.same_in5 == 0]), ("1-4", z[(z.same_in5 >= 1) & (z.same_in5 <= 4)]), ("5+", z[z.same_in5 >= 5]), ("books holding that side: 0-4", z[z.same_open <= 4]), ("5-14", z[(z.same_open >= 5) & (z.same_open <= 14)]), ("15+", z[z.same_open >= 15]),
                       ("5x+ and same-side entries 5+", x[x.same_in5 >= 5]), ("5x+ and 1-4", x[(x.same_in5 >= 1) & (x.same_in5 < 5)]), ("5x+ and none", x[x.same_in5 == 0]), ("5x+ and books holding 5+", x[x.same_open >= 5]), ("5x+ and holding under 5", x[x.same_open < 5]),
                       ("5x+ more same than opposite", x[x.same_in5 > x.opp_in5]), ("5x+ not more same", x[x.same_in5 <= x.opp_in5])): print(f"   {lab:32s}", s(q))
        print("GREEKS (fresh k=1.0), thirds: all volumes, then 5x+")
        for nm, q0 in (("all", z), ("5x+", x)):
            for c in ("delta", "gamma", "d_delta60", "gamma_x60", "d_delta300", "gamma_x300", "d_iv300", "iv"):
                q = q0.dropna(subset=[c]) if c in q0 else q0.iloc[:0]
                if len(q) < 30: print(f"   {nm} {c:11s} too few ({len(q)})"); continue
                q = q.assign(b=pd.qcut(q[c], 3, labels=["low", "mid", "high"], duplicates="drop")); print(f"   {nm} {c:11s}", " | ".join(f"{b}: n {len(g)} won {100*(g.r10=='W').mean():3.0f} lost {100*(g.r10=='L').mean():3.0f} X1 {g.X1.mean():+5.1f}" for b, g in q.groupby("b")))
        print("entry: spread median % first 5 min", z[z.open5].spread_pct.median(), "| later", z[~z.open5].spread_pct.median(), "| ask over last price, first 5 min median %", round(float((100*(z[z.open5].entry/z[z.open5].ltp-1)).median()), 2))
