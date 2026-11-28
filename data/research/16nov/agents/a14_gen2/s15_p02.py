"""s15: p02_top1 (the forecast book with its entry line at the artefact's 99th percentile). Is it a lucky pick among
four prediction books, or is there a dose-response behind it? In p02_clock (line at the 95th percentile, 297 trades)
the trigger text carries the forecast edge and the line: if the forecast means anything, trades with a higher edge
should do better. Also: which artefact each day used (walk-forward or not), where its trades fall (expiry, clock),
and its record against its own control (p02_ctl_mom: same sampler, same +5 / -5 % exit)."""
import json
import re
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import common as C
import numpy as np
import pandas as pd

pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
d = pd.read_pickle(r"D:\ApexOptions\data\research\16nov\agents\a14_gen2\o_cells.pkl")
reg = json.load(open(r"D:\ApexOptions\apex\predict\registry.json"))
arts = [(a["effective_from"], a["trained_through"], a["training_sessions"], a["lines"]["0.95"], a["lines"]["0.99"]) for a in reg["artefacts"]]
print("artefacts (effective from, trained through, sessions, 95 % line, 99 % line):")
for a in arts:
    print("  ", a[0], a[1], a[2], round(a[3], 4), round(a[4], 4))
pat = re.compile(r"edge ([+-][0-9.]+) at or above the entry line ([+-][0-9.]+)")
for book in ("p02_clock", "p02_top1", "p05_adaptive"):
    g = d[d.book == book].copy()
    m = g.why.astype(str).str.extract(pat).astype(float)
    g["edge"], g["line"] = m[0], m[1]
    print(f"\n{book}: {len(g)} trades, edge parsed in {int(g.edge.notna().sum())}; entry line by day:",
          g.groupby("day").line.median().round(4).to_dict())
    print("  by day: n, sum LTP, sum ask-bid, win rate")
    print(g.groupby("day").agg(n=("ret_pct", "size"), ltp=("ret_pct", "sum"), ab=("ret_ab", "sum"), win=("win", "mean"),
                               dte=("dte_in", "first")).round(2).to_string())
    g["x"] = g.edge / g.line
    if book == "p02_clock":
        g["bucket"] = pd.cut(g.x, [0, 1.15, 1.4, 1.8, 99], labels=["1.00-1.15", "1.15-1.4", "1.4-1.8", "1.8+"])
        print("  dose-response in p02_clock, by edge / line:")
        print(g.groupby("bucket", observed=True).agg(n=("ret_ab", "size"), days=("day", "nunique"), mean_ab=("ret_ab", "mean"),
                                                     win=("win", "mean"), sum_ab=("ret_ab", "sum")).round(3).to_string())
        r = g[["x", "ret_ab"]].dropna()
        print(f"  rank correlation of edge/line with the ask-bid return: {r.x.rank().corr(r.ret_ab.rank()):+.3f} on {len(r)} trades")
        # within-day (demeaned by day) rank correlation, so a good day with high edges does not drive it
        r2 = g.dropna(subset=["x"]).copy()
        r2["xr"] = r2.groupby("day").x.rank(pct=True); r2["rr2"] = r2.groupby("day").ret_ab.rank(pct=True)
        print(f"  the same within days: {r2.xr.corr(r2.rr2):+.3f}")
    print("  expiry day or not:", g.groupby(g.dte_in == 0).agg(n=("ret_ab", "size"), days=("day", "nunique"), mean_ab=("ret_ab", "mean"),
                                                                 sum_ab=("ret_ab", "sum")).round(2).to_dict("index"))
    print("  reasons:", g.reason.astype(str).str.slice(0, 16).value_counts().to_dict(), " median hold s", g.hold_s.median())
g = d[d.book == "p02_top1"]
c = d[d.book == "p02_ctl_mom"]
days = sorted(g.day.unique())
print("\np02_top1 against its control on the days p02_top1 traded:")
print(pd.DataFrame({"top1_n": g.groupby("day").size(), "top1_ab": g.groupby("day").ret_ab.sum(), "ctl_n": c[c.day.isin(days)].groupby("day").size(),
                    "ctl_ab": c[c.day.isin(days)].groupby("day").ret_ab.sum()}).round(1).to_string())
w, n = int((g.ret_pct > 0).sum()), len(g)
from math import comb
p = sum(comb(n, k) for k in range(w, n + 1)) / 2 ** n
print(f"p02_top1 winners {w} of {n} ({w / n:.1%}); a fair coin gives that many or more with probability {p:.3f} (trades are not independent: "
      f"76 % of them sit on three expiry days)")
