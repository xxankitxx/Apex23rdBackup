"""S4: the day gauges' tercile cuts from the four-year lab BEFORE 2024-11-14 (normal days), then the found split's
families split by those fixed cuts (a check of the four-year hypothesis, not a fit)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\regime")
import numpy as np, pandas as pd
import h4, regime_lib as RL, sim

G = []
for D in h4.load():
    if D["day"] >= "2024-11-14" or not D["em"]:
        continue
    c = np.asarray(D["c"], float); em = D["em"]; dc = np.diff(c[:61])
    G.append(dict(day=D["day"], typ="expiry" if D["dte0"] else "normal", gap=abs(D["o"][0] - D["pc"]) / em if D["pc"] else np.nan,
                  rv1h=np.std(dc) / (em / np.sqrt(375)), pb1015=RL.p_busy(c, em)[59]))
G = pd.DataFrame(G)
cuts = {k: [float(x) for x in G[G.typ == "normal"][k].quantile([1 / 3, 2 / 3])] for k in ("gap", "rv1h", "pb1015")}
cuts_all = {k: [float(x) for x in G[k].quantile([1 / 3, 2 / 3])] for k in ("gap", "rv1h")}
print("four-year pre-2024-11-14 tercile cuts (normal days):", cuts, "| all days:", cuts_all)
json.dump(cuts, open(os.path.join(sim.HERE, "gauge_cuts.json"), "w"))
c, dd = sim.load("found")
dd = dd.copy(); dd["gap"] = dd.gap_em.abs()
for k in ("rv1h", "gap"):
    dd[k + "_t"] = np.digitize(dd[k], cuts[k])
print(dd.groupby("typ")[["rv1h", "gap"]].describe().round(2).T.to_string())
x = c[c.ok.astype(bool)].merge(dd[["day", "rv1h_t", "gap_t"]], on="day")
x["st"] = pd.cut(x.pb, [-1, 0.3, 0.7, 2], labels=["calm", "mid", "busy"], right=False)
x = x[x.i >= 3600]
pd.set_option("display.width", 250)
for k in ("rv1h_t", "gap_t"):
    print("\nfound, entries after 10:15, by", k, "(0 lo, 1 mid, 2 hi tercile of the four-year cuts): mean ret (count)")
    print(x.pivot_table(index=["typ", "fam"], columns=k, values="ret", aggfunc=["mean", "count"]).round(2).to_string())
print("\ndays per tercile", dd.groupby(["typ", "rv1h_t"]).size().to_dict(), dd.groupby(["typ", "gap_t"]).size().to_dict())
