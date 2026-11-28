"""s02: the lay of the land on the blind-buy grid (s01): what a blind buy earns by day type, and what the plain
DIRECTION triggers earn before any option-side gate. Nothing here is a proposal; it is the yardstick for the gates."""
import numpy as np

import gridlib as G

df = G.load()
print(f"grid: {len(df)} blind buys, {df['day'].nunique()} sessions, every 30 s, both sides, champion ladder\n")
print("== a blind buy ==")
for name, m in (("all", df["exp"] >= 0), ("normal days (dte >= 1)", df["exp"] == 0), ("expiry days", df["exp"] == 1),
                ("day before expiry (dte 1)", df["dte"] == 1), ("far days (dte >= 2)", df["dte"] >= 2)):
    print(G.line(name, G.ev(df, m)))
print("\n   by session:")
for d, g in df.groupby("day"):
    print(f"   {d} dte {int(g['dte'].iloc[0])}  CE mean {g[g.side == 'CE']['ret'].mean():+6.2f}  PE mean {g[g.side == 'PE']['ret'].mean():+6.2f}  "
          f"med iv {g['o_iv'].median():5.1f}  med rent900 {g['rent900'].median():5.2f}  med req {g['req'].median():5.1f} pts  "
          f"med theta10 {g['theta10_pct'].median():4.1f} %  med gam25 {g['gam25'].median():.3f}  med spread {g['spread_pct'].median():.2f} %")

print("\n== option-side medians by day type ==")
for name, m in (("far", df["dte"] >= 2), ("d1", df["dte"] == 1), ("expiry", df["exp"] == 1)):
    g = df[m]
    print(f"{name:7s} ask {g['ask'].median():6.1f}  delta {g['o_delta'].median():.2f}  gamma {g['o_gamma'].median():.5f}  theta/min {g['o_theta'].median():.3f}  "
          f"iv {g['o_iv'].median():5.1f}  rv_ann900 {g['rv_ann900'].median():5.1f}  iv/rv {g['iv_rv900'].median():4.2f}  rent900 {g['rent900'].median():4.2f}  "
          f"req10 {g['req'].median():5.1f}  |m600| med {g['m600'].abs().median():5.1f}  rng600 med {g['rng600'].median():5.1f}")

print("\n== plain direction triggers (state, not edge), ladder exits ==")
trig = {
    "new 5-min high/low in the direction (b300>0)": df["b300"] > 0,
    "new 10-min high/low (b600>0)": df["b600"] > 0,
    "new 20-min high/low (b1200>0)": df["b1200"] > 0,
    "new 30-min high/low (b1800>0)": df["b1800"] > 0,
    "new 60-min high/low (b3600>0)": df["b3600"] > 0,
    "5-min move >= 10 pts (m300>=10)": df["m300"] >= 10,
    "5-min move >= 20 pts": df["m300"] >= 20,
    "10-min move >= 15 pts": df["m600"] >= 15,
    "10-min move >= 25 pts": df["m600"] >= 25,
    "10-min move >= 40 pts": df["m600"] >= 40,
    "AGAINST a 10-min move >= 25 (m600<=-25)": df["m600"] <= -25,
    "AGAINST a 20-min move >= 40 (m1200<=-40)": df["m1200"] <= -40,
}
for dt_name, dm in (("normal", df["exp"] == 0), ("expiry", df["exp"] == 1), ("d1", df["dte"] == 1), ("far", df["dte"] >= 2)):
    print(f"-- {dt_name} --")
    for name, m in trig.items():
        print(G.line(name, G.ev(df, m & dm)))
