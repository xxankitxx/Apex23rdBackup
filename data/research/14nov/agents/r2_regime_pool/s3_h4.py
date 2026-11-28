"""S3: does the switch hold on the four-year 1-minute lab BEFORE 2024-11-14 (never the holdout year)?
(a) the intraday HMM state (regime_lib.p_busy on the 1-minute closes up to the entry bar) against the per-trade result
    of trend entries (pullback, breakout) and fade entries (the stretch fades, opening-range fades) from search4y;
(b) day gauges known by 10:15 (gap, opening drive, first-hour realised vol, er of the first hour, prior-day range,
    all in em units) against the after-10:15 day result of the trend and fade families."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\regime")
import numpy as np, pandas as pd
import h4, regime_lib as RL

S = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\work\h1\search4y.parquet")
S = S[S.day < "2024-11-14"]
ALL = [D for D in h4.load() if D["day"] < "2024-11-14"]
TREND = ["pullback W20 pb0.5", "pullback W20 pb0.4", "breakout W10 z0.6", "breakout W20 z1.0", "with the day's move at 12:30"]
FADE = ["fade a 20m move of 0.6 sigma", "fade a 60m move of 0.7 sigma", "fade a 20m move of 0.4 sigma", "opening range 30m FADE",
        "opening range 60m FADE", "back to VWAP from 0.4 sigma"]
PB = {}; G = []
for D in ALL:
    c = np.asarray(D["c"], float); em = D["em"]
    if not em:
        continue
    PB[D["day"]] = RL.p_busy(c, em)
    o0 = D["o"][0]; dc = np.diff(c[:61])
    G.append(dict(day=D["day"], typ="expiry" if D["dte0"] else "normal", gap=abs(o0 - D["pc"]) / em if D["pc"] else np.nan,
                  drive=abs(c[59] - o0) / em, rv1h=np.std(dc) / (em / np.sqrt(375)), er1h=abs(c[59] - c[0]) / max(np.abs(dc[:59]).sum(), 1e-9),
                  prng=D["prng"] / em if D["prng"] else np.nan, pb1015=PB[D["day"]][59]))
G = pd.DataFrame(G).set_index("day")
S = S[S.variant.isin(TREND + FADE) & S.day.isin(PB.keys())].copy()
S["pb"] = [PB[d][b] if b < len(PB[d]) else np.nan for d, b in zip(S.day, S.b_in)]
S["typ"] = G.typ.reindex(S.day).to_numpy()
S["st"] = pd.cut(S.pb, [-1, 0.3, 0.7, 2], labels=["calm", "mid", "busy"], right=False)
S["grp"] = np.where(S.variant.isin(TREND), "TREND", "FADE")
pd.set_option("display.width", 250)
print("sessions", len(G), "normal", int((G.typ == "normal").sum()), "expiry", int((G.typ == "expiry").sum()), "trades", len(S))
print("\n(a) per-trade mean by HMM state at entry (2022-12 .. 2024-11-13, 1-minute lab, model option)")
print(S.pivot_table(index=["typ", "grp", "variant"], columns="st", values="ret", aggfunc=["count", "mean"], observed=True).round(2).to_string())
print(S.pivot_table(index=["typ", "grp"], columns="st", values="ret", aggfunc=["count", "mean"], observed=True).round(2).to_string())
# by half-year, to see if the state split is stable
S["half"] = S.day.str[:4] + "H" + ((S.day.str[5:7].astype(int) - 1) // 6 + 1).astype(str)
print(S.pivot_table(index=["typ", "grp", "half"], columns="st", values="ret", aggfunc="mean", observed=True).round(2).to_string())
print("\n(b) day gauges at 10:15 (terciles) vs after-10:15 per-day sums (per family, mean per session)")
A = S[S.b_in >= 60]
for typ in ("normal", "expiry"):
    g = G[G.typ == typ]
    dsum = A[A.typ == typ].groupby(["day", "grp"]).ret.sum().unstack().reindex(g.index).fillna(0.0)
    dsum = dsum / pd.Series({"TREND": len(TREND), "FADE": len(FADE)})
    for k in ("gap", "drive", "rv1h", "er1h", "prng", "pb1015"):
        q = pd.qcut(g[k], 3, labels=["lo", "mid", "hi"], duplicates="drop")
        t = dsum.groupby(q, observed=True).mean().round(2)
        t["n"] = q.value_counts()
        print(typ, k, " | ".join(f"{i}: trend {r.TREND:+.2f} fade {r.FADE:+.2f} (n {int(r.n)})" for i, r in t.iterrows()))
