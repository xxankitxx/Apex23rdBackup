"""sisters / s3 (found only, screening). s2 showed fading a nifty stretch while banknifty stayed quiet (in its own sigma
units) loses at every z (t -3.2 at z 0.4). Mirror: FOLLOW a nifty-only stretch (the move is not the banks; the
non-bank heavyweights' flows persist), and compare the follow family split by banknifty quiet / banknifty along.
Plus the expiry-day follow without the correlation switch (is the switch doing anything there?)."""
import os, sys, glob, itertools
os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\sisters")
import numpy as np, pandas as pd
import scr, arena

FE = r"D:\ApexOptions\data\research\hist_wx\feat"
A, B = arena.SPLITS["found"]
look, dd, C, have = scr.load("found")
F = {}
for p in sorted(glob.glob(os.path.join(FE, "*.parquet"))):
    d = os.path.basename(p)[:10]
    if A <= d <= B and d in have:
        M = pd.read_parquet(p)
        M = M[[c for c in M.columns if not c.startswith("y_")]]
        g = scr.feats(M)
        n1 = g.f_mom1.fillna(0.0); b1 = g.sis_ban1.fillna(0.0)
        sn = n1.rolling(60, min_periods=20).std(); sb = b1.rolling(60, min_periods=20).std()
        for k in (10, 15, 20, 30):
            g[f"zn{k}"] = (g.npath - g.npath.shift(k)) / (sn * np.sqrt(k))
            g[f"zb{k}"] = (g.bpath - g.bpath.shift(k)) / (sb * np.sqrt(k))
        F[d] = g
EXP = {d for d in F if arena.is_expiry(d)}
ROWS = []; NV = [0]; KEEP = {}


def run(name, sig, types=("normal",)):
    T = scr.simulate(sig)
    r = scr.score(T, name=name, types=types)
    ROWS.extend(r); NV[0] += 1; KEEP[name] = T
    arena.record("sisters", name, pd.DataFrame(r), "screen s3 (tab lookup, found only)")
    return r


def edges(day, g, up, dn, gap, lad, tmin=5, tmax=344):
    out = []; last = {1: -999, -1: -999}
    mins = g.minute.to_numpy()
    for sg, m in ((1, up), (-1, dn)):
        m = np.asarray(m, bool)
        prev = np.r_[False, m[:-1]]
        for j in np.flatnonzero(m & ~prev):
            mi = int(mins[j])
            if tmin <= mi <= tmax and mi - last[sg] >= gap:
                out.append((day, mi, "CE" if sg > 0 else "PE", lad)); last[sg] = mi
    return out


def own(W, z, q, cond, lad="A", expiry=False, way="follow", gap=20):
    sig = []
    for d, g in F.items():
        if (d in EXP) != expiry:
            continue
        mv = g.npath - g.npath.shift(W)
        up_st = (mv >= z * g.c_em).to_numpy(); dn_st = (mv <= -z * g.c_em).to_numpy()
        zb, zn = g[f"zb{W}"], g[f"zn{W}"]
        if cond == "bn_quiet":
            k = (zb.abs() < q * zn.abs()).to_numpy()
        elif cond == "bn_along":
            k = ((zb.abs() >= q * zn.abs()) & (np.sign(zb) == np.sign(zn))).to_numpy()
        else:
            k = np.ones(len(g), bool)
        up, dn = up_st & k, dn_st & k
        if way == "fade":
            up, dn = dn, up
        sig += edges(d, g, up, dn, gap, lad, tmin=max(25, W + 5))
    return sig


for W, z, cond in itertools.product((15, 20, 30), (0.3, 0.4, 0.5), ("bn_quiet", "bn_along")):
    run(f"own_follow{W}_z{z}_{cond}_q0.6_A", own(W, z, 0.6, cond))
for q in (0.4, 0.8):
    for W, z in ((20, 0.4), (20, 0.5)):
        run(f"own_follow{W}_z{z}_bn_quiet_q{q}_A", own(W, z, q, "bn_quiet"))
for W, z, cond in itertools.product((20,), (0.4, 0.5), ("bn_quiet",)):
    run(f"own_follow{W}_z{z}_{cond}_q0.6_B", own(W, z, 0.6, cond, "B"))
# expiry: follow15 without the correlation switch, and split by banknifty
for z, cond, lad in itertools.product((0.3, 0.4), ("all", "bn_quiet", "bn_along"), ("A", "C")):
    run(f"exp_own_follow15_z{z}_{cond}_{lad}", own(15, z, 0.6, cond, lad, expiry=True), ("expiry",))

R = scr.show(ROWS)
R.to_csv(os.path.join(scr.HERE, "s3_screen.csv"), index=False)
print("variants screened (s3):", NV[0])
for nm in ("own_follow20_z0.4_bn_quiet_q0.6_A", "own_follow20_z0.5_bn_quiet_q0.6_A", "own_follow15_z0.4_bn_quiet_q0.6_A"):
    T = KEEP[nm]
    if not len(T):
        continue
    T = T.copy(); T["mon"] = T.day.str[:7]; T["hr"] = (T.minute // 60)
    print(f"\n{nm}: by month and by hour")
    print(T.groupby("mon").ret.agg(["count", "mean", "sum"]).round(2).T.to_string())
    print(T.groupby("hr").ret.agg(["count", "mean", "sum"]).round(2).T.to_string())
    print("side:", T.groupby("side").ret.agg(["count", "mean"]).round(2).to_dict())
