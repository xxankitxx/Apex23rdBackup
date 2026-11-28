"""Read x1_trades.parquet (found split only) and print conditional tables for the opening events."""
import os, sys
import numpy as np, pandas as pd
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
T = pd.read_parquet(os.path.join(OUT, "x1_trades.parquet")); F = pd.read_parquet(os.path.join(OUT, "x1_days.parquet"))
T = T.merge(F, on=["day", "typ"], how="left")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)


def agg(g):
    r = g.ret
    return pd.Series(dict(n=len(r), mean=round(r.mean(), 2), med=round(r.median(), 2), win=round(100 * (r > 0).mean()), t=round(r.mean() / (r.std(ddof=1) / np.sqrt(len(r))), 2) if len(r) > 2 else np.nan))


which = sys.argv[1] if len(sys.argv) > 1 else "all"
print("days:", F.groupby("typ").size().to_dict(), "M present:", F.groupby("typ").hasM.sum().to_dict())
if which in ("all", "base"):
    for typ in ("normal", "expiry"):
        S = T[(T.typ == typ)]
        print(f"\n=== {typ}: every event, rule x exit (mean % a trade, n, win %, t)")
        print(S.groupby(["ev", "rule", "exitv"]).apply(agg).unstack("exitv").to_string())
if which in ("all", "gap"):
    for typ in ("normal", "expiry"):
        S = T[(T.typ == typ) & T.ev.str.startswith("orb") & (T.exitv == "base")].copy()
        S["gaprel"] = np.where(S.gz.abs() < 0.15, "flat", np.where(np.sign(S.gz) == np.sign(S.dirn), "with_gap", "against_gap"))
        print(f"\n=== {typ}: ORB events by break relative to the gap (|gz|>=0.15), base exit")
        print(S.groupby(["ev", "gaprel", "rule"]).apply(agg).unstack("rule").to_string())
if which in ("all", "width"):
    for typ in ("normal",):
        S = T[(T.typ == typ) & T.ev.str.startswith("orb") & (T.exitv == "base")].copy()
        S["wz"] = S.orw / S.em
        S["wbin"] = S.groupby("ev").wz.transform(lambda x: pd.qcut(x, 3, labels=["narrow", "mid", "wide"]))
        print(f"\n=== {typ}: ORB events by range width tercile (range / em), base exit")
        print(S.groupby(["ev", "wbin", "rule"]).apply(agg).unstack("rule").to_string())
        print(S.groupby(["ev", "wbin"]).wz.median().unstack().round(3).to_string())
if which in ("all", "drive"):
    for typ in ("normal", "expiry"):
        S = T[(T.typ == typ) & T.ev.str.startswith("drv") & (T.exitv == "base")].copy()
        S["rule2"] = np.where((S.side == "CE") == (S.mv > 0), "follow", "fade")
        S["mbin"] = pd.cut(S.mv.abs(), [0, 0.1, 0.2, 0.3, 0.45, 9], labels=["<.1", ".1-.2", ".2-.3", ".3-.45", ">.45"])
        print(f"\n=== {typ}: fixed-time drive: |move since open| / em bins, fade vs follow, base exit")
        print(S.groupby(["ev", "mbin", "rule2"]).apply(agg).unstack("rule2").to_string())
if which in ("all", "gapev"):
    for typ in ("normal", "expiry"):
        S = T[(T.typ == typ) & T.ev.str.startswith("gap") & (T.exitv == "base")].copy()
        S["rule2"] = np.where((S.side == "CE") == (S.gz > 0), "go", "fill")
        S["gbin"] = pd.cut(S.gz.abs(), [0, 0.1, 0.2, 0.35, 9], labels=["<.1", ".1-.2", ".2-.35", ">.35"])
        print(f"\n=== {typ}: gap events, |gap| / em bins, fill vs go")
        print(S.groupby(["ev", "gbin", "rule2"]).apply(agg).unstack("rule2").to_string())
