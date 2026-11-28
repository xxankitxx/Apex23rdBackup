"""sisters / s1: screen the sister families on the FOUND split through the outcome table (scr.py). Every variant is
logged with arena.record (note 'screen'). Families:
  LEAD  banknifty (beta-scaled) ran ahead of nifty over k min -> buy nifty its way (catch-up)
  SMT   nifty makes a new W-min extreme the banknifty does not confirm -> fade nifty (and the mirror)
  FADE  the known stretched-move fade (20-min move >= z em), split by what banknifty did
  REL   relative strength since the open (sisters minus nifty): expiry-day catch-up, normal-day both ways
  CORR  the 30-min nifty/banknifty correlation as a switch between fading and following
"""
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
        F[d] = scr.feats(M)
print("sessions with features", len(F))
EXP = {d for d in F if arena.is_expiry(d)}
ROWS = []
NV = [0]


def run(name, sig, types=("normal", "expiry")):
    T = scr.simulate(sig)
    r = scr.score(T, name=name, types=types)
    ROWS.extend(r)
    NV[0] += 1
    arena.record("sisters", name, pd.DataFrame(r), "screen (tab lookup, found only)")
    return r


def edges(day, g, up, dn, gap, lad, side_up="CE", side_dn="PE", tmin=5, tmax=344):
    out = []; last = {1: -999, -1: -999}
    mins = g.minute.to_numpy()
    for sg, m in ((1, up), (-1, dn)):
        m = np.asarray(m, bool)
        prev = np.r_[False, m[:-1]]
        for j in np.flatnonzero(m & ~prev):
            mi = int(mins[j])
            if mi < tmin or mi > tmax:
                continue
            if mi - last[sg] >= gap:
                out.append((day, mi, side_up if sg > 0 else side_dn, lad)); last[sg] = mi
    return out


# ── LEAD ───────────────────────────────────────────────────────────────────────────────────────────────────────────
for k, a, lad in itertools.product((1, 3, 5), (1.0, 1.5, 2.0), ("A", "C")):
    sig = []
    for d, g in F.items():
        if d in EXP:
            continue
        sk = g.c_em * np.sqrt(k / 375.0)
        x = g[f"blead{k}"]
        sig += edges(d, g, (x >= a * sk).to_numpy(), (x <= -a * sk).to_numpy(), 10, lad)
    run(f"lead_k{k}_a{a}_{lad}", sig, ("normal",))
for k, a, lad in itertools.product((1, 5), (1.0, 2.0), ("A", "C")):
    sig = []
    for d, g in F.items():
        if d not in EXP:
            continue
        sk = g.c_em * np.sqrt(k / 375.0)
        x = g[f"blead{k}"]
        sig += edges(d, g, (x >= a * sk).to_numpy(), (x <= -a * sk).to_numpy(), 10, lad)
    run(f"lead_exp_k{k}_a{a}_{lad}", sig, ("expiry",))

# ── SMT divergence ─────────────────────────────────────────────────────────────────────────────────────────────────
for W, r_, mode, lad in itertools.product((20, 60), (0.3, 0.5), ("fade_n", "follow_b"), ("A", "C")):
    sig = []
    for d, g in F.items():
        if d in EXP:
            continue
        sW = g.c_em * np.sqrt(W / 375.0)
        n_hi = g.npath >= g[f"npath_hi{W}"]; n_lo = g.npath <= g[f"npath_lo{W}"]
        b_hi = g.bpath >= g[f"bpath_hi{W}"]; b_lo = g.bpath <= g[f"bpath_lo{W}"]
        n_up = (g.npath - g[f"npath_lo{W}"]) >= r_ * sW * 2      # a real high: the range below it is r x the W-min sigma x 2
        n_dn = (g[f"npath_hi{W}"] - g.npath) >= r_ * sW * 2
        if mode == "fade_n":      # nifty new high, banknifty fails -> PE ; nifty new low, banknifty holds -> CE
            up = (n_lo & ~b_lo & n_dn).to_numpy(); dn = (n_hi & ~b_hi & n_up).to_numpy()
        else:                     # banknifty new high, nifty fails -> CE (nifty to follow) ; mirror -> PE
            up = (b_hi & ~n_hi).to_numpy() & (g.npath - g[f"npath_lo{W}"] >= 0).to_numpy() & ((g.bpath - g[f"bpath_lo{W}"]) * g.beta_b >= r_ * sW * 2).to_numpy()
            dn = (b_lo & ~n_lo).to_numpy() & ((g[f"bpath_hi{W}"] - g.bpath) * g.beta_b >= r_ * sW * 2).to_numpy()
        sig += edges(d, g, up, dn, 15, lad, tmin=W + 5)
    run(f"smt_{mode}_W{W}_r{r_}_{lad}", sig, ("normal",))

# ── FADE split by banknifty ────────────────────────────────────────────────────────────────────────────────────────
for z, cond in itertools.product((0.4, 0.5, 0.6), ("all", "bn_lag", "bn_conf")):
    sig = []
    for d, g in F.items():
        if d in EXP:
            continue
        mv = g.npath - g.npath.shift(20)
        em = g.c_em
        lead = g.blead15                                   # >0 banknifty-implied move above nifty's
        st_up = (mv >= z * em); st_dn = (mv <= -z * em)
        if cond == "bn_lag":                               # nifty ran further than its banknifty-implied move
            st_up &= lead < 0; st_dn &= lead > 0
        elif cond == "bn_conf":
            st_up &= lead >= 0; st_dn &= lead <= 0
        # fade: stretched up -> PE, stretched down -> CE
        sig += edges(d, g, st_dn.to_numpy(), st_up.to_numpy(), 20, "A", tmin=25)
    run(f"fade20_z{z}_{cond}_A", sig, ("normal",))

# ── REL since the open ─────────────────────────────────────────────────────────────────────────────────────────────
for t0, rr, lad, way in itertools.product((45, 90), (0.10, 0.25), ("A", "B", "C"), ("follow",)):
    sig = []
    for d, g in F.items():
        if d not in EXP:
            continue
        x = g.relcum / g.c_em
        sig += edges(d, g, (x >= rr).to_numpy(), (x <= -rr).to_numpy(), 30, lad, tmin=t0, tmax=300)
    run(f"rel_exp_t{t0}_r{rr}_{lad}", sig, ("expiry",))
for t0, rr, way in itertools.product((45, 90), (0.10, 0.25), ("follow", "fade")):
    sig = []
    for d, g in F.items():
        if d in EXP:
            continue
        x = g.relcum / g.c_em
        up, dn = (x >= rr).to_numpy(), (x <= -rr).to_numpy()
        if way == "fade":
            up, dn = dn, up
        sig += edges(d, g, up, dn, 30, "A", tmin=t0, tmax=330)
    run(f"rel_norm_t{t0}_r{rr}_{way}_A", sig, ("normal",))

# ── CORR switch: low correlation -> fade a smaller stretch; high correlation -> follow a 15-min move ────────────────
for c0, z in itertools.product((0.3, 0.5), (0.3, 0.4)):
    sig = []
    for d, g in F.items():
        if d in EXP:
            continue
        mv = g.npath - g.npath.shift(15)
        lo = g.corr30 < c0
        sig += edges(d, g, (lo & (mv <= -z * g.c_em)).to_numpy(), (lo & (mv >= z * g.c_em)).to_numpy(), 20, "A", tmin=35)
    run(f"corr_lo{c0}_fade15_z{z}_A", sig, ("normal",))
for c0, z in itertools.product((0.6, 0.75), (0.3, 0.4)):
    sig = []
    for d, g in F.items():
        if d in EXP:
            continue
        mv = g.npath - g.npath.shift(15)
        hi = g.corr30 > c0
        sig += edges(d, g, (hi & (mv >= z * g.c_em)).to_numpy(), (hi & (mv <= -z * g.c_em)).to_numpy(), 20, "A", tmin=35)
    run(f"corr_hi{c0}_follow15_z{z}_A", sig, ("normal",))

R = scr.show(ROWS)
R.to_csv(os.path.join(scr.HERE, "s1_screen.csv"), index=False)
print("variants screened:", NV[0])
print("\ncorr(n1, b1), corr(n1, f1) pooled:",
      np.corrcoef(pd.concat(F.values()).f_mom1.fillna(0), pd.concat(F.values()).sis_ban1.fillna(0))[0, 1].round(3),
      np.corrcoef(pd.concat(F.values()).f_mom1.fillna(0), pd.concat(F.values()).sis_fin1.fillna(0))[0, 1].round(3))
print("corr30 quantiles:", pd.concat(F.values()).corr30.quantile([.1, .25, .5, .75, .9]).round(2).to_dict())
