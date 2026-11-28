"""heavyweights / x9_thrust: the breadth thrust, explored (found split only, outcome tables). Thrust = the mean of the
basket's 1-minute weighted breadth over the last W minutes >= b (nearly every heavyweight rising minute after minute).
Normal days: fade it (buy against). Expiry days: follow it. Every variant is logged. Stability: the found split's two
halves (May-Jul, Aug-Oct) and time of day are printed for the plateau cells."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import numpy as np, pandas as pd
import scrn, arena

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
G = pd.read_parquet(os.path.join(HERE, "x1_found.parquet"))
G = G[[c for c in G.columns if not c.startswith("y_") and not c.startswith("r_")]].copy()
r1 = G.hw_brd1.fillna(0.0)
for W in (3, 8):
    G[f"brd{W}"] = r1.groupby(G.day).transform(lambda s: s.rolling(W, min_periods=max(2, W // 2)).mean())
# brd5 already in the table (hwlib.feats, per day)


def ed(up, dn, lad, gap=20, tmin=10, tmax=344):
    out = []
    for side, c in (("CE", up), ("PE", dn)):
        c = c.fillna(False)
        e = c & ~c.groupby(G.day).shift(1, fill_value=False) & G.minute.between(tmin, tmax)
        last = {}
        for r in G.loc[e, ["day", "minute"]].itertuples(index=False):
            if r.minute - last.get(r.day, -999) >= gap:
                out.append((r.day, r.minute, side, lad)); last[r.day] = r.minute
    return pd.DataFrame(out, columns=["day", "minute", "side", "lad"])


rows = []; keep = {}
t0 = time.time()
for W in (3, 5, 8):
    for b in (0.5, 0.6, 0.7):
        for lad in ("A", "H20", "C"):
            for mode in ("fade", "follow"):
                up, dn = G[f"brd{W}"] >= b, G[f"brd{W}"] <= -b
                S = ed(dn, up, lad) if mode == "fade" else ed(up, dn, lad)
                name = f"thrust{W}_b{b}_{mode}_{lad}"
                T = scrn.simulate(S)
                r = scrn.score(T, name=name)
                rows.extend(r); keep[name] = T
                arena.record("heavyweights", "screen:" + name, pd.DataFrame(r), note="screen on found (outcome tables), not arena.evaluate")
print("seconds", round(time.time() - t0))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(HERE, "x9_thrust.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_rows", 500):
    for typ in ("normal", "expiry"):
        x = R[R.days == typ]
        print(x.pivot_table(index=["name"], values=["n", "per_trade", "day_sum", "t", "gain"]).round(2).to_string())
# stability of the cells: halves and time of day
cut = "2026-08-01"
for name in ("thrust5_b0.6_fade_A", "thrust5_b0.6_fade_H20", "thrust5_b0.5_fade_H20", "thrust3_b0.6_fade_H20", "thrust5_b0.6_follow_H20", "thrust5_b0.6_follow_A"):
    T = keep[name].copy()
    T["typ"] = np.where(T.day.map(arena.is_expiry), "E", "N")
    T["half"] = np.where(T.day < cut, "h1", "h2")
    T["tod"] = pd.cut(T.minute, [0, 105, 225, 345], labels=["am", "mid", "pm"])
    print(name)
    print(T.groupby(["typ", "half"]).ret.agg(["count", "mean", lambda r: (r > 0).mean()]).round(2).to_string())
    print(T.groupby(["typ", "tod"]).ret.agg(["count", "mean"]).round(2).to_string())
