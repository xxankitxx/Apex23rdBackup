"""sisters / s2 (found only, screening): the co-movement switch. When nifty and banknifty 1-min moves are highly
correlated over the last 30/60 min (a market-wide flow, not a rotation), follow a W-min move of z day-sigmas; is the
correlation what makes it work (baseline without it)? Plus the stretched-move fade split by banknifty's move in its own
sigma units (the beta-free divergence). Every variant logged."""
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
        g["corr60"] = n1.rolling(60, min_periods=40).corr(b1)
        sn = n1.rolling(60, min_periods=20).std(); sb = b1.rolling(60, min_periods=20).std()
        for k in (15, 20):
            g[f"zn{k}"] = (g.npath - g.npath.shift(k)) / (sn * np.sqrt(k))
            g[f"zb{k}"] = (g.bpath - g.bpath.shift(k)) / (sb * np.sqrt(k))
        F[d] = g
EXP = {d for d in F if arena.is_expiry(d)}
ROWS = []; NV = [0]; KEEP = {}


def run(name, sig, types=("normal",)):
    T = scr.simulate(sig)
    r = scr.score(T, name=name, types=types)
    ROWS.extend(r); NV[0] += 1; KEEP[name] = T
    arena.record("sisters", name, pd.DataFrame(r), "screen s2 (tab lookup, found only)")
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


def follow(W, z, cc=None, c0=None, lad="A", expiry=False):
    sig = []
    for d, g in F.items():
        if (d in EXP) != expiry:
            continue
        mv = g.npath - g.npath.shift(W)
        ok = np.ones(len(g), bool) if cc is None else (g[cc] > c0).to_numpy()
        sig += edges(d, g, ok & (mv >= z * g.c_em).to_numpy(), ok & (mv <= -z * g.c_em).to_numpy(), 20, lad, tmin=max(35, W + 5))
    return sig


# 1. baseline: follow a W-min move with no sister condition
for W, z in itertools.product((15, 20), (0.3, 0.4, 0.5)):
    run(f"follow{W}_z{z}_nocorr_A", follow(W, z))
# 2. the switch on: correlation above c0
for cc, c0, W, z, lad in itertools.product(("corr30",), (0.5, 0.6, 0.7, 0.8), (15, 20), (0.3, 0.4, 0.5), ("A", "B")):
    run(f"follow{W}_z{z}_{cc}>{c0}_{lad}", follow(W, z, cc, c0, lad))
for c0, W, z in itertools.product((0.6, 0.7), (15, 20), (0.4,)):
    run(f"follow{W}_z{z}_corr60>{c0}_A", follow(W, z, "corr60", c0, "A"))
# 3. the same switch on expiry days
for c0, z, lad in itertools.product((0.6, 0.75), (0.3, 0.4), ("A", "C")):
    run(f"exp_follow15_z{z}_corr30>{c0}_{lad}", follow(15, z, "corr30", c0, lad, expiry=True), ("expiry",))
# 4. fade split by banknifty's own-sigma move (beta free): nifty stretched, banknifty not (zb small) vs both
for z, cond in itertools.product((0.4, 0.5, 0.6), ("bn_quiet", "bn_too")):
    sig = []
    for d, g in F.items():
        if d in EXP:
            continue
        mv = g.npath - g.npath.shift(20)
        up_st = mv >= z * g.c_em; dn_st = mv <= -z * g.c_em
        q = (g.zb20.abs() < g.zn20.abs() * 0.6) if cond == "bn_quiet" else (g.zb20.abs() >= g.zn20.abs() * 0.6) & (np.sign(g.zb20) == np.sign(g.zn20))
        sig += edges(d, g, (dn_st & q).to_numpy(), (up_st & q).to_numpy(), 20, "A", tmin=25)
    run(f"fade20_z{z}_{cond}_A", sig)

R = scr.show(ROWS)
R.to_csv(os.path.join(scr.HERE, "s2_screen.csv"), index=False)
print("variants screened (s2):", NV[0])

# stability of the switch: by month and by hour, for a central variant and its no-corr baseline
for nm in ("follow15_z0.4_corr30>0.6_A", "follow15_z0.4_corr30>0.7_A", "follow15_z0.4_nocorr_A", "follow20_z0.4_corr30>0.6_A"):
    T = KEEP[nm]
    if not len(T):
        continue
    T = T.copy(); T["mon"] = T.day.str[:7]; T["hr"] = (T.minute // 60)
    print(f"\n{nm}: by month (n, mean ret, sum ret) and by hour")
    print(T.groupby("mon").ret.agg(["count", "mean", "sum"]).round(2).T.to_string())
    print(T.groupby("hr").ret.agg(["count", "mean", "sum"]).round(2).T.to_string())
    print("side:", T.groupby("side").ret.agg(["count", "mean"]).round(2).to_dict())
