"""s03: do the option-side gates select better buys? Event study on the blind-buy grid (s01).

For every gate: the buys where it is ON against the buys where it is OFF, inside the same sessions (paired by
session; t over sessions), on three populations: every blind buy, buys WITH a 10-minute move of 15+ points, and buys
at a new 10-minute high / low. Normal days and expiry days apart. `tested` counts the gate lines printed.
"""
import numpy as np

import gridlib as G

df = G.load()
ok = np.isfinite(df["ret"])

gates = {
    # idea 1: the option is cheap against delivered movement
    "rent600>=1 (10-min realised var >= implied)": df["rent600"] >= 1.0,
    "rent900>=0.75": df["rent900"] >= 0.75,
    "rent900>=1": df["rent900"] >= 1.0,
    "rent900>=1.5": df["rent900"] >= 1.5,
    "rent1800>=1": df["rent1800"] >= 1.0,
    "ATM IV <= its day median (iv_rich<=0)": df["iv_rich"] <= 0,
    "ATM IV not rising, 5 min (iv300<=0)": df["iv300"] <= 0,
    "ATM IV rising 5 min by 0.3+ vol pts": df["iv300"] >= 0.3,
    "ATM IV not rising, 15 min (iv900<=0)": df["iv900"] <= 0,
    # idea 4: the required-move test
    "delivered net 10m >= required(+10 %,10m)": df["req_ratio"] >= 1.0,
    "delivered net 10m >= 0.5 x required": df["req_ratio"] >= 0.5,
    "delivered RANGE 10m >= required": df["req_ratio_rng"] >= 1.0,
    "delivered RANGE 10m >= 1.5 x required": df["req_ratio_rng"] >= 1.5,
    "net 10m >= required(+5 %,10m)": df["m600"] >= df["req10_5"],
    "net 15m >= required(+10 %,15m)": df["m900"] >= df["req15_10"],
    "net 5m >= required(+5 %,5m)": df["m300"] >= df["req5_5"],
    # idea 2: the straddle turning up
    "straddle up over 5 min (strad_chg300>0)": df["strad_chg300"] > 0,
    "straddle up over 15 min": df["strad_chg900"] > 0,
    "straddle >= 2 % above its 30-min low": df["strad_up1800"] >= 2.0,
    "straddle >= 2 % above 30-min low, low >= 2 min old": (df["strad_up1800"] >= 2.0) & (df["strad_minago1800"] >= 120),
    "straddle >= 3 % above its 60-min low": df["strad_up3600"] >= 3.0,
    "long decay then up: <= -5 % vs open and up 5 min": (df["strad_vs_open"] <= -5.0) & (df["strad_chg300"] > 0),
    "long decay then up: 60-min chg <= -3 %, 5-min chg > 0": (df["strad_chg3600"] <= -3.0) & (df["strad_chg300"] > 0),
    # idea 3: gamma-rich
    "gamma-rich: 25 pts adds >= 0.05 delta": df["gam25"] >= 0.05,
    "gamma-rich: 25 pts adds >= 0.03 delta": df["gam25"] >= 0.03,
    "theta: 10 min costs <= 1 % of premium": df["theta10_pct"] <= 1.0,
    "theta: 10 min costs >= 5 % of premium": df["theta10_pct"] >= 5.0,
    "tight 30-min range: rng1800 <= 0.25 x straddle": df["rng1800"] <= 0.25 * df["straddle"],
    "tight 30-min range: rng1800 <= 0.15 x straddle": df["rng1800"] <= 0.15 * df["straddle"],
    "afternoon (from 12:30)": df["mins"] >= 750,
    "spread <= 0.2 % of premium": df["spread_pct"] <= 0.20,
}
pops = {
    "every blind buy": ok,
    "with a 10-min move of 15+ pts (m600>=15)": ok & (df["m600"] >= 15),
    "at a new 10-min high/low (b600>0)": ok & (df["b600"] > 0),
}
n = 0
for dname, dm in (("NORMAL days (8)", df["exp"] == 0), ("EXPIRY days (4)", df["exp"] == 1)):
    for pname, pm in pops.items():
        base = G.ev(df, pm & dm)
        print(f"\n=== {dname} | {pname}: n {base['n']}, mean {base['mean']:+.2f}, win {100 * base['win']:.0f} %, day-mean {base['dmean']:+.2f} ===")
        print(f"{'gate':<52s} {'on n':>6s} {'on mean':>8s} {'win':>5s} {'off mean':>9s} {'days':>5s} {'on-off':>7s} {'t':>6s} {'days+':>6s}")
        for gname, gm in gates.items():
            on, off = pm & dm & gm, pm & dm & ~gm
            a, b, p = G.ev(df, on), G.ev(df, off), G.paired(df, on, off)
            n += 1
            print(f"{gname:<52s} {a['n']:6d} {a['mean']:+8.2f} {100 * a['win'] if a['n'] else 0:4.0f}% {b['mean']:+9.2f} {p['days']:5d} {p['diff']:+7.2f} {p['t']:+6.2f} {p['pos']:3d}/{p['days']}")
print(f"\ntested: {n} gate x population x day-type lines ({len(gates)} gates)")
