"""s07: the seconds when the LIVE account is flat (the only seconds a book pooled behind it can trade). Blind-buy grid
(s01) with the account's state (s06). Direction definitions, alone and with each option-side gate. Normal days and
expiry days apart. Exploratory: `tested` counts every line; a line matters only if it holds on nearly all sessions.
"""
import numpy as np
import pandas as pd

import gridlib as G

df = G.load()
a = pd.read_parquet(G.os.path.join(G.HERE, "grid_acct.parquet"))
df = df.merge(a, on=["day", "i", "side"], how="left")
flat = df["acct"] == "flat"
sg = df["sg"]
dirs = {
    "any side": df["exp"] >= 0,
    "VWAP side (futures above VWAP for a call)": df["vwap_d"] * sg > 0,
    "against VWAP side": df["vwap_d"] * sg < 0,
    "with the last hour, 20+ pts (m3600>=20)": df["m3600"] >= 20,
    "against the last hour, 20+ pts": df["m3600"] <= -20,
    "with the last 30 min, 15+ pts": df["m1800"] >= 15,
    "above the day's open (below for a put)": df["mv_open"] * sg > 0,
    "outer quarter of the day's range, with": df["day_pos"] * sg > 0.25,
    "outer quarter of the day's range, against": df["day_pos"] * sg < -0.25,
}
gates = {
    "(no gate)": df["exp"] >= 0,
    "rent900>=1": df["rent900"] >= 1.0,
    "rent900<0.5": df["rent900"] < 0.5,
    "10m range >= required move": df["req_ratio_rng"] >= 1.0,
    "10m range < required move": df["req_ratio_rng"] < 1.0,
    "ATM IV <= day median": df["iv_rich"] <= 0,
    "ATM IV > day median": df["iv_rich"] > 0,
    "ATM IV falling 15 min": df["iv900"] <= 0,
    "ATM IV rising 15 min": df["iv900"] > 0,
    "straddle up 5 min": df["strad_chg300"] > 0,
    "new 10-min hi/lo in the direction": df["b600"] > 0,
    "dipped 5+ pts in 5 min (m300<=-5)": df["m300"] <= -5,
    "pushed 5+ pts in 5 min (m300>=5)": df["m300"] >= 5,
    "quiet 5 min (|m300|<5)": df["m300"].abs() < 5,
    "afternoon (from 12:30)": df["mins"] >= 750,
    "morning (before 11:00)": df["mins"] < 660,
}
n = 0
rows = []
for dn, dm in (("NORMAL", df["exp"] == 0), ("EXPIRY", df["exp"] == 1)):
    for k, d in dirs.items():
        print(f"\n== {dn}, account flat | {k} ==")
        for gk, gm in gates.items():
            e = G.ev(df, dm & flat & d & gm)
            n += 1
            print(G.line(gk, e))
            rows.append(dict(daytype=dn, direction=k, gate=gk, **e))
print(f"\ntested: {n} lines")
pd.DataFrame(rows).to_csv(G.os.path.join(G.HERE, "out_s07_table.csv"), index=False)
