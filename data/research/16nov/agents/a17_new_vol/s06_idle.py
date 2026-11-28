"""s06: where is there room beside the live account? The blind-buy grid (s01) split by what the LIVE account was doing
at that second (lab.account(): flat, or holding a call / a put), and the option-side gates on the FLAT seconds only.

The split by the account's state is a DIAGNOSTIC of the data (it uses the account's recorded trades); the gates
themselves read only what was known at the second.
"""
from datetime import datetime

import numpy as np

import gridlib as G
from common import lab
from apex import config

df = G.load()
res = lab.account()
df["acct"] = "flat"
df["to_next"] = np.nan          # seconds from this second to the account's next entry (diagnostic only)
df["since_last"] = np.nan       # seconds since the account's last exit (known at the time)
df["last_ret"] = np.nan         # the account's last trade result (known at the time)
for day, g in df.groupby("day"):
    y, m, d = (int(x) for x in day.split("-"))
    t_open = datetime(y, m, d, 9, 15, tzinfo=config.IST).timestamp()
    ts = t_open + g["i"].to_numpy()
    st = np.array(["flat"] * len(g), dtype=object)
    nxt = np.full(len(g), np.nan)
    sl = np.full(len(g), np.nan)
    lr = np.full(len(g), np.nan)
    for t in res[day]["trades"]:
        rr = t.get("rr") or str(t.get("key")).split("|")[4]
        inside = (ts >= t["trigger_t"]) & (ts < t["t_out"])
        st[inside] = "hold_" + rr
        before = ts < t["trigger_t"]
        cand = t["trigger_t"] - ts
        nxt = np.where(before & (np.isnan(nxt) | (cand < nxt)), cand, nxt)
        after = ts >= t["t_out"]
        c2 = ts - t["t_out"]
        upd = after & (np.isnan(sl) | (c2 < sl))
        sl = np.where(upd, c2, sl)
        lr = np.where(upd, t["ret_pct"], lr)
    df.loc[g.index, "acct"] = st
    df.loc[g.index, "to_next"] = nxt
    df.loc[g.index, "since_last"] = sl
    df.loc[g.index, "last_ret"] = lr

df["same"] = ((df["acct"] == "hold_CE") & (df["side"] == "CE")) | ((df["acct"] == "hold_PE") & (df["side"] == "PE"))
df["opp"] = (df["acct"] != "flat") & ~df["same"]
flat = df["acct"] == "flat"
print("share of grid seconds with the live account flat:", round(float(flat.mean()), 3))
for dn, dm in (("NORMAL", df["exp"] == 0), ("EXPIRY", df["exp"] == 1)):
    print(f"\n== {dn}: a blind buy by the live account's state at that second ==")
    print(G.line("account flat", G.ev(df, dm & flat)))
    print(G.line("account holding the SAME side", G.ev(df, dm & df["same"])))
    print(G.line("account holding the OTHER side", G.ev(df, dm & df["opp"])))
    print(G.line("flat, next account entry within 10 min", G.ev(df, dm & flat & (df["to_next"] <= 600))))
    print(G.line("flat, no account entry for 30+ min", G.ev(df, dm & flat & ~(df["to_next"] <= 1800))))
    print(G.line("flat, account's last exit < 10 min ago", G.ev(df, dm & flat & (df["since_last"] <= 600))))
    print(G.line("flat, last exit 30+ min ago or none yet", G.ev(df, dm & flat & ~(df["since_last"] <= 1800))))

gates = {
    "plain: new 10-min hi/lo": df["b600"] > 0,
    "plain: net 10-min >= 25": df["m600"] >= 25,
    "RM-net: net 10m >= required": df["req_ratio"] >= 1.0,
    "RM-rng: 10m range >= required": df["req_ratio_rng"] >= 1.0,
    "CH: rent900 >= 1": df["rent900"] >= 1.0,
    "CH-brk: new 10-min hi/lo & rent900>=1": (df["b600"] > 0) & (df["rent900"] >= 1.0),
    "CH-brk: new 10-min hi/lo & rent600>=1": (df["b600"] > 0) & (df["rent600"] >= 1.0),
    "CH-net: net 10m >= 15 & rent900>=1": (df["m600"] >= 15) & (df["rent900"] >= 1.0),
    "new 10-min hi/lo & rent900 < 1": (df["b600"] > 0) & (df["rent900"] < 1.0),
    "net 10m >= 15 & rent900 < 1": (df["m600"] >= 15) & (df["rent900"] < 1.0),
    "AGAINST net 10m >= 25": df["m600"] <= -25,
    "AGAINST net 20m >= 40": df["m1200"] <= -40,
    "with net 60m >= 40 (m3600>=40)": df["m3600"] >= 40,
    "with net 60m >= 40 & net 10m in [-10, 10]": (df["m3600"] >= 40) & (df["m600"].abs() <= 10),
    "with net 60m >= 40 & pulled back (m600 <= -10)": (df["m3600"] >= 40) & (df["m600"] <= -10),
}
for dn, dm in (("NORMAL", df["exp"] == 0), ("EXPIRY", df["exp"] == 1)):
    for sn, sm in (("account FLAT", flat), ("account flat, last exit 30+ min ago or none yet", flat & ~(df["since_last"] <= 1800)), ("ALL seconds", df["exp"] >= 0)):
        print(f"\n== {dn} | {sn} ==")
        for k, gm in gates.items():
            print(G.line(k, G.ev(df, dm & sm & gm)))
df[["day", "i", "side", "acct", "to_next", "since_last", "last_ret"]].to_parquet(G.os.path.join(G.HERE, "grid_acct.parquet"))
