"""heavyweights / x12_normal: on NORMAL days, the expiry finding's interplay: a 3-minute index move WITH a heavyweight
breadth thrust vs WITHOUT one; follow and fade, fixed 20-min hold and the default ladder; found split, outcome tables,
with a one-minute-delay check for anything positive. Every variant logged."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import numpy as np, pandas as pd
import scrn, arena

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
G = pd.read_parquet(os.path.join(HERE, "x1_found.parquet"))
G = G[[c for c in G.columns if not c.startswith("y_") and not c.startswith("r_")]].copy()
G = G[~G.day.map(arena.is_expiry)].reset_index(drop=True)
r1 = G.hw_brd1.fillna(0.0)
G["brd3"] = r1.groupby(G.day).transform(lambda s: s.rolling(3, min_periods=2).mean())
G["zN3"] = G.groupby("day").npath.transform(lambda s: s - s.shift(3)) / G.em


def ed(up, dn, gap=20, tmin=10, tmax=344):
    out = []
    for side, c in (("CE", up), ("PE", dn)):
        c = c.fillna(False)
        e = c & ~c.groupby(G.day).shift(1, fill_value=False) & G.minute.between(tmin, tmax)
        last = {}
        for r in G.loc[e, ["day", "minute"]].itertuples(index=False):
            if r.minute - last.get(r.day, -999) >= gap:
                out.append((r.day, r.minute, side)); last[r.day] = r.minute
    return pd.DataFrame(out, columns=["day", "minute", "side"])


def go(name, S, lad, delay=0):
    S = S.assign(minute=S.minute + delay, lad=lad)
    T = scrn.simulate(S[["day", "minute", "side", "lad"]])
    r = scrn.score(T, name=name, types=("normal",))
    arena.record("heavyweights", "screen:" + name, pd.DataFrame(r), note="screen on found normal days (outcome tables)")
    x = r[0]
    h = T.assign(h=np.where(T.day < "2026-08-01", "h1", "h2")).groupby("h").ret.mean().round(2).to_dict() if len(T) else {}
    print(f"{name:36s} n={x['n']:4d} /day={x['per_day']} win={x['win']} per_trade={x['per_trade']} day_sum={x['day_sum']} t={x['t']} gain={x['gain']} halves={h}")
    return x


for q in (0.08, 0.12):
    wt_up, wt_dn = (G.zN3 >= q) & (G.brd3 >= 0.6), (G.zN3 <= -q) & (G.brd3 <= -0.6)
    nt_up, nt_dn = (G.zN3 >= q) & (G.brd3 < 0.6), (G.zN3 <= -q) & (G.brd3 > -0.6)
    for lad in ("H20", "A"):
        res = {
            f"N_price{q}_thrust_follow_{lad}": ed(wt_up, wt_dn),
            f"N_price{q}_thrust_fade_{lad}": ed(wt_dn, wt_up),
            f"N_price{q}_narrow_follow_{lad}": ed(nt_up, nt_dn),
            f"N_price{q}_narrow_fade_{lad}": ed(nt_dn, nt_up),
        }
        for name, S in res.items():
            x = go(name, S, lad)
            if x.get("per_trade") and x["per_trade"] > 0.5:
                go(name + "_d1", S, lad, delay=1)
