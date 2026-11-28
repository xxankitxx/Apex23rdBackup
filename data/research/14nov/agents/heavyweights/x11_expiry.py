"""heavyweights / x11_expiry: on expiry days, does the heavyweight BREADTH thrust add anything over a plain price
thrust? Follow rules with a fixed 20-min hold (and 10-min), found split, outcome tables. Every variant logged."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import numpy as np, pandas as pd
import scrn, arena

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
G = pd.read_parquet(os.path.join(HERE, "x1_found.parquet"))
G = G[[c for c in G.columns if not c.startswith("y_") and not c.startswith("r_")]].copy()
G = G[G.day.map(arena.is_expiry)].reset_index(drop=True)
r1 = G.hw_brd1.fillna(0.0)
G["brd3"] = r1.groupby(G.day).transform(lambda s: s.rolling(3, min_periods=2).mean())
G["zN3"] = G.groupby("day").npath.transform(lambda s: s - s.shift(3)) / G.em
G["zH3"] = G.groupby("day").hpath.transform(lambda s: s - s.shift(3)) / G.em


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


def go(name, up, dn, lad):
    T = scrn.simulate(ed(up, dn, lad))
    r = scrn.score(T, name=name, types=("expiry",))
    arena.record("heavyweights", "screen:" + name, pd.DataFrame(r), note="screen on found expiry days (outcome tables)")
    x = r[0]
    pdays = T.groupby("day").ret.sum()
    print(f"{name:34s} n={x['n']:4d} /day={x['per_day']} win={x['win']} per_trade={x['per_trade']} day_sum={x['day_sum']} t={x['t']} "
          f"up={x['up']} dn={x['dn']} worst={x['worst']} days_traded={len(pdays)} top3_share={pdays.nlargest(3).sum() / max(pdays.sum(), 1e-9):.2f}")


for lad in ("H20", "H10"):
    go(f"E_thrust3_b0.6_{lad}", G.brd3 >= 0.6, G.brd3 <= -0.6, lad)
    for z in (0.06, 0.08, 0.10, 0.13):
        go(f"E_price3_z{z}_{lad}", G.zN3 >= z, G.zN3 <= -z, lad)
    go(f"E_price3_z0.08_and_thrust_{lad}", (G.zN3 >= 0.08) & (G.brd3 >= 0.6), (G.zN3 <= -0.08) & (G.brd3 <= -0.6), lad)
    go(f"E_price3_z0.08_not_thrust_{lad}", (G.zN3 >= 0.08) & (G.brd3 < 0.6), (G.zN3 <= -0.08) & (G.brd3 > -0.6), lad)
    go(f"E_thrust3_b0.6_not_price_{lad}", (G.brd3 >= 0.6) & (G.zN3 < 0.08), (G.brd3 <= -0.6) & (G.zN3 > -0.08), lad)
