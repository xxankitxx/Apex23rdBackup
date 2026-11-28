"""heavyweights / x5_screen: screen the heavyweight families on the found split (outcome tables, scrn.py). Every
variant screened is logged to trials.jsonl (arena.record, note 'screen'). Inputs are the x1 table's features, each
computed from rows <= m (hwlib.feats); y_* columns are never read here."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import numpy as np, pandas as pd
import scrn, arena

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
G = pd.read_parquet(os.path.join(HERE, "x1_found.parquet"))
G = G[[c for c in G.columns if not c.startswith("y_") and not c.startswith("r_")]].copy()
G["z1"] = G.hw_lead1 / G.em; G["z5"] = G.hw_lead5 / G.em; G["z15"] = G.hw_lead15 / G.em
G["cdivz"] = G.cdiv / G.em
G["prev"] = G.groupby("day").minute.shift(1)


def lv(up, dn, lad, tmin=5, tmax=344):
    m = G.minute.between(tmin, tmax)
    a = G.loc[up.fillna(False) & m, ["day", "minute"]].assign(side="CE", lad=lad)
    b = G.loc[dn.fillna(False) & m, ["day", "minute"]].assign(side="PE", lad=lad)
    return pd.concat([a, b])


def ed(up, dn, lad, gap=20, tmin=5, tmax=344):
    out = []
    for side, c in (("CE", up), ("PE", dn)):
        c = c.fillna(False)
        e = c & ~c.groupby(G.day).shift(1, fill_value=False) & G.minute.between(tmin, tmax)
        last = {}
        for r in G.loc[e, ["day", "minute"]].itertuples(index=False):
            if r.minute - last.get(r.day, -999) >= gap:
                out.append((r.day, r.minute, side, lad)); last[r.day] = r.minute
    return pd.DataFrame(out, columns=["day", "minute", "side", "lad"])


rows = []
nvar = 0


def run(name, S, flip=False):
    global nvar
    if flip:
        S = S.assign(side=S.side.map({"CE": "PE", "PE": "CE"}))
    T = scrn.simulate(S)
    r = scrn.score(T, name=name)
    rows.extend(r); nvar += 1
    arena.record("heavyweights", "screen:" + name, pd.DataFrame(r), note="screen on found (outcome tables), not arena.evaluate")


# 1. short-horizon lead: the basket moved more than the future in the last 1 / 5 minutes -> the future follows
for lad in ("H5", "H10", "H20", "S20"):
    for q in (0.02, 0.03, 0.045):
        run(f"lead1_q{q}_{lad}", lv(G.z1 >= q, G.z1 <= -q, lad))
    for q in (0.03, 0.05):
        run(f"lead5_q{q}_{lad}", lv(G.z5 >= q, G.z5 <= -q, lad))
    run(f"lead1&5_q0.02_{lad}", lv((G.z1 >= 0.02) & (G.z5 >= 0.02), (G.z1 <= -0.02) & (G.z5 <= -0.02), lad))
run("lead1_q0.03_H10_FLIP", lv(G.z1 >= 0.03, G.z1 <= -0.03, "H10"), flip=True)
# 2. day-long basket strength (cdiv): heavyweights ahead of the index on the day -> calls
for lad in ("A", "B", "H20"):
    for c in (0.15, 0.25, 0.35):
        run(f"cdiv_c{c}_{lad}", ed(G.cdivz >= c, G.cdivz <= -c, lad, gap=30, tmin=30))
# 3. bank rotation over 60 min: banks far ahead of the rest -> reversal (puts); far behind -> calls
for lad in ("A", "B", "H20"):
    for b in (0.3, 0.45, 0.6):
        run(f"bankrev60_b{b}_{lad}", ed(G.zbx60 <= -b, G.zbx60 >= b, lad, gap=30, tmin=65))
    run(f"bankfollow60_b0.45_{lad}", ed(G.zbx60 >= 0.45, G.zbx60 <= -0.45, lad, gap=30, tmin=65))
# 4. fade a 20-min index move when the basket did NOT confirm it (narrow move) / when it did (broad)
for lad in ("A", "B", "H20"):
    for a in (0.4, 0.6):
        run(f"narrowfade20_a{a}_{lad}", ed((G.zN20 <= -a) & (G.zv20 >= 0.0), (G.zN20 >= a) & (G.zv20 <= 0.0), lad, gap=20, tmin=25))
        run(f"broadfade20_a{a}_{lad}", ed((G.zN20 <= -a) & (G.zv20 < 0.0), (G.zN20 >= a) & (G.zv20 > 0.0), lad, gap=20, tmin=25))
# 5. breadth thrust over 5 minutes (mean 1-min breadth >= 0.6), both directions
for lad in ("A", "H10", "H20"):
    run(f"thrust5_follow_{lad}", ed(G.brd5 >= 0.6, G.brd5 <= -0.6, lad, gap=20, tmin=10))
    run(f"thrust5_fade_{lad}", ed(G.brd5 <= -0.6, G.brd5 >= 0.6, lad, gap=20, tmin=10))

R = scrn.show(rows)
R.to_csv(os.path.join(HERE, "x5_screen.csv"), index=False)
print("variants screened:", nvar)
