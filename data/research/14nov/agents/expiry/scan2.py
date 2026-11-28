"""scan 2 (found, expiry): the follow family in detail - plateau over look-back, threshold, start time, gate, mode."""
import sys, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\expiry")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
from tsim import Lab, edges, OUT
import arena

L = Lab("found")
F = L.F
F["z15"] = F["z15"]
m = F.m.to_numpy()
res = []


def run(fam, params, up, dn, mode="edge", gap=0, exits=("E", "W", "L")):
    up = np.nan_to_num(np.asarray(up, float)) > 0; dn = np.nan_to_num(np.asarray(dn, float)) > 0
    if mode == "edge":
        up = edges(F, up, gap); dn = edges(F, dn, gap)
    side = np.where(up, "CE", np.where(dn, "PE", None))
    for ex in exits:
        tr = L.sim(up | dn, side, ex)
        res.append(dict(fam=fam, params=params, mode=mode, ex=ex, **L.score(tr)))


rv = F.rv15_rel.to_numpy()
for Lm in (5, 10, 15, 20, 30):
    z = F[f"z{Lm}"].to_numpy()
    for thr in (0.2, 0.25, 0.3, 0.35, 0.4, 0.5):
        if Lm == 5 and thr > 0.35:
            continue
        for m0 in (0, 135, 195):
            t = m >= m0
            run("follow", f"z{Lm}>={thr} m>={m0}", t & (z >= thr), t & (z <= -thr), "edge", gap=Lm)
            if m0 == 0:
                run("follow", f"z{Lm}>={thr} m>={m0}", t & (z >= thr), t & (z <= -thr), "state")
                run("follow_rv", f"z{Lm}>={thr} rv>=1", t & (z >= thr) & (rv >= 1), t & (z <= -thr) & (rv >= 1), "edge", gap=Lm)
R = pd.DataFrame(res)
R.to_csv(OUT + r"\scan2_found.csv", index=False)
for r in res:
    arena.record("expiry", f"tsim2:{r['fam']}:{r['params']}:{r['mode']}:{r['ex']}", pd.DataFrame([r]), "table-sim scan2, found split, expiry days")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 1000)
print(R.to_string(index=False))
# plateau summary: mean over the grid of day_sum and t per (L, exit, m0)
R["L"] = R.params.str.extract(r"z(\d+)").astype(int)
R["m0"] = R.params.str.extract(r"m>=(\d+)")
print(R[R.fam == "follow"].groupby(["mode", "m0", "ex", "L"])[["day_sum", "t", "per_trade"]].mean().round(2).unstack("L").to_string())
