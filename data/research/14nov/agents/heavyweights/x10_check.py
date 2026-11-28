"""heavyweights / x10_check: robustness of the thrust cells on found (outcome tables): by side, by entry delay
(0 / 1 / 2 minutes after the thrust minute: de-correlates the entry from a stale option close), by half, and overlap
with the price fade (20-min move >= 0.6 day-sigmas). Every variant logged."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import numpy as np, pandas as pd
import scrn, arena

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
G = pd.read_parquet(os.path.join(HERE, "x1_found.parquet"))
G = G[[c for c in G.columns if not c.startswith("y_") and not c.startswith("r_")]].copy()
r1 = G.hw_brd1.fillna(0.0)
G["brd3"] = r1.groupby(G.day).transform(lambda s: s.rolling(3, min_periods=2).mean())
G["typ"] = np.where(G.day.map(arena.is_expiry), "E", "N")


def ed(up, dn, gap=20, tmin=10, tmax=344):
    out = []
    for side, c in (("CE", up), ("PE", dn)):
        c = c.fillna(False)
        e = c & ~c.groupby(G.day).shift(1, fill_value=False) & G.minute.between(tmin, tmax)
        last = {}
        for r in G.loc[e, ["day", "minute", "zN20"]].itertuples(index=False):
            if r.minute - last.get(r.day, -999) >= gap:
                out.append((r.day, r.minute, side, r.zN20)); last[r.day] = r.minute
    return pd.DataFrame(out, columns=["day", "minute", "side", "zN20"])


cells = {"N_fade_W5_b0.6": ("N", "fade", "brd5", 0.6), "N_fade_W3_b0.6": ("N", "fade", "brd3", 0.6), "N_fade_W5_b0.5": ("N", "fade", "brd5", 0.5),
         "E_follow_W3_b0.6": ("E", "follow", "brd3", 0.6), "E_follow_W3_b0.5": ("E", "follow", "brd3", 0.5), "E_follow_W5_b0.5": ("E", "follow", "brd5", 0.5)}
for name, (typ, mode, col, b) in cells.items():
    up, dn = (G[col] >= b) & (G.typ == typ), (G[col] <= -b) & (G.typ == typ)
    S = ed(dn, up) if mode == "fade" else ed(up, dn)
    for lad in ("H20", "A"):
        for delay in (0, 1, 2):
            S2 = S.assign(minute=S.minute + delay, lad=lad)
            T = scrn.simulate(S2[["day", "minute", "side", "lad"]])
            r = scrn.score(T, name=f"{name}_{lad}_d{delay}", types=("normal" if typ == "N" else "expiry",))
            arena.record("heavyweights", "screen:" + r[0]["name"], pd.DataFrame(r), note="screen on found (outcome tables), robustness")
            x = r[0]
            bys = T.groupby("side").ret.agg(["count", "mean"]).round(2).to_dict("index")
            h = T.assign(h=np.where(T.day < "2026-08-01", "h1", "h2")).groupby("h").ret.mean().round(2).to_dict()
            print(f"{name:18s} {lad:3s} d{delay} n={x['n']:4d} /day={x['per_day']} win={x['win']} per_trade={x['per_trade']} day_sum={x['day_sum']} t={x['t']} gain={x['gain']} sides={bys} halves={h}")
    # overlap with the price fade's stretch (|20-min move| >= 0.6 day-sigmas, against the thrust's side)
    st = (S.zN20.abs() >= 0.6).mean()
    print(f"{name}: signals {len(S)}, share already stretched |zN20|>=0.6: {st:.2f}, median |zN20| {S.zN20.abs().median():.2f}")
