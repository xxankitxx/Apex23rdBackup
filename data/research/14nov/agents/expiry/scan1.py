"""scan 1 on the found split's expiry days: broad families on the harness's own trade table (tsim)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\expiry")
import numpy as np, pandas as pd
from tsim import Lab, edges, OUT

L = Lab("found")
F = L.F
res = []


def rule(up, dn, s_up, s_dn, mode="edge", gap=0):
    up = np.nan_to_num(np.asarray(up, float)) > 0; dn = np.nan_to_num(np.asarray(dn, float)) > 0
    if mode == "edge":
        up = edges(F, up, gap); dn = edges(F, dn, gap)
    side = np.where(up, s_up, np.where(dn, s_dn, None))
    return up | dn, side


def run(fam, params, up, dn, s_up, s_dn, mode="edge", gap=0, exits=("E", "W", "L")):
    mk, sd = rule(up, dn, s_up, s_dn, mode, gap)
    for ex in exits:
        tr = L.sim(mk, sd, ex)
        res.append(dict(fam=fam, params=params, mode=mode, ex=ex, **L.score(tr)))


m = F.m.to_numpy()
# C. blind windows (baselines)
for a, b in ((1, 45), (45, 135), (135, 225), (225, 285), (285, 325)):
    w = (m >= a) & (m < b)
    run("blind_CE", f"{a}-{b}", w, np.zeros(len(F)), "CE", "PE", mode="state")
    run("blind_PE", f"{a}-{b}", np.zeros(len(F)), w, "CE", "PE", mode="state")
# A/B. fade / follow the L-minute move of z day-sigmas
for Lm in (10, 20, 30, 60):
    z = F[f"z{Lm}"].to_numpy()
    for thr in (0.3, 0.45, 0.6, 0.8):
        for mode in ("edge", "state"):
            run("fade", f"z{Lm}>={thr}", z >= thr, z <= -thr, "PE", "CE", mode, gap=Lm if mode == "edge" else 0)
            run("follow", f"z{Lm}>={thr}", z >= thr, z <= -thr, "CE", "PE", mode, gap=Lm if mode == "edge" else 0)
# D. pin to the nearest 100 strike, afternoon
k = F.k100.to_numpy()
for ms in (150, 210, 270):
    for d in (15, 25, 35):
        aft = m >= ms
        run("pin100_toward", f"m>={ms} |k|>={d}", aft & (k <= -d), aft & (k >= d), "CE", "PE", "edge")
        run("pin100_away", f"m>={ms} |k|>={d}", aft & (k >= d), aft & (k <= -d), "CE", "PE", "edge")
# E. OI walls
cd, pd_ = F.o_wall_call_dist.to_numpy(), F.o_wall_put_dist.to_numpy()
for d in (10, 20, 35):
    run("wall_fade", f"d<={d}", pd_ <= d, cd <= d, "CE", "PE", "edge", gap=15)
    run("wall_break", f"d<={d}", cd <= d, pd_ <= d, "CE", "PE", "edge", gap=15)
# F. VWAP
vz = F.f_vwap_d.to_numpy() / F.em.to_numpy()
for x in (0.2, 0.35, 0.5):
    run("vwap_revert", f"x>={x}", vz <= -x, vz >= x, "CE", "PE", "edge", gap=20)
    run("vwap_follow", f"x>={x}", vz >= x, vz <= -x, "CE", "PE", "edge", gap=20)
# G. opening range (15 min)
ou, od = F.or_up.to_numpy(), F.or_dn.to_numpy()
for b in (0.0, 0.1, 0.2):
    first_u = edges(F, np.nan_to_num(ou) > b, 10 ** 6); first_d = edges(F, np.nan_to_num(od) > b, 10 ** 6)
    run("or_follow", f"b>{b}", first_u, first_d, "CE", "PE", "state")
    run("or_fade", f"b>{b}", first_u, first_d, "PE", "CE", "state")
# H. day extreme
dp, dr = F.daypos.to_numpy(), F.dayrngz.to_numpy()
for x in (0.5, 0.8, 1.2):
    run("dayx_fade", f"rng>={x}", (dp >= 0.49) & (dr >= x), (dp <= -0.49) & (dr >= x), "PE", "CE", "edge", gap=15)
    run("dayx_follow", f"rng>={x}", (dp >= 0.49) & (dr >= x), (dp <= -0.49) & (dr >= x), "CE", "PE", "edge", gap=15)
# I. realised vs implied with the 15-minute direction
rv = F.rv15_rel.to_numpy(); z15 = F.z15.to_numpy()
for r in (1.0, 1.3, 1.6):
    run("rv_follow", f"rv>={r}", (rv >= r) & (z15 > 0.15), (rv >= r) & (z15 < -0.15), "CE", "PE", "edge", gap=15)
    run("rv_fade", f"rv>={r}", (rv >= r) & (z15 > 0.15), (rv >= r) & (z15 < -0.15), "PE", "CE", "edge", gap=15)
R = pd.DataFrame(res)
R.to_csv(OUT + r"\scan1_found.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 1000)
print(R.to_string(index=False))
