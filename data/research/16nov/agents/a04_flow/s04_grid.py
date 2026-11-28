"""s04: the wide search, with an honest account of chance.

Every numeric flow item (45 raw + 8 direction-aware derived) x 7 quantile thresholds x 2 directions, plus the
categorical items, plus the 44 natural-threshold conditions of s03 and their mirrors: each as a veto on c20_9y, on all
its trades and restricted to one entry mode (EXP brk / NORM pb). For each: blocked trades, winners, sum, days and the
z-score of the blocked sum against blocking the same number of trades at random INSIDE each day (the analytic twin of
lab.veto_test's shuffle; the exact shuffle p is computed for the survivors).

Chance: the returns are shuffled inside each day 2,000 times and the WHOLE search is repeated on each shuffle. That
gives (a) how many conditions clear the trade-level bar when there is nothing to find, and (b) how good the best
condition looks when there is nothing to find (family-wise p of our best).

Trade-level bar (README section 5): blocks >= 8 trades on >= 4 days, blocked sum < 0, blocked winners <= 35 % of the
blocked, one-sided p <= 0.05.
"""
import time

import numpy as np
import pandas as pd

import flowlib as F
from flowlib import lab
import s03_hypotheses as S3

pd.set_option("display.width", 280)
pd.set_option("display.max_rows", 500)
pd.set_option("display.max_columns", 60)
t0 = time.time()

BOOK = "c20_9y"
RY = F.rows(BOOK)
FY = F.frame(RY)
ret = FY.ret_pct.to_numpy(float)
days = FY.day.to_numpy()
mode = FY["mode"].to_numpy()
n = len(ret)
udays = list(dict.fromkeys(days))
DI = np.stack([(days == d).astype(float) for d in udays], axis=1)        # n x 13
dsign = np.array([F.D(t) for _, _, t in RY])


def col(item):
    out = []
    for _, _, t in RY:
        v = (t.get("weather_trig") or {}).get(item)
        out.append(np.nan if v is None or isinstance(v, (str, bool)) else float(v))
    return np.array(out, float)


def cat(item):
    return np.array([(t.get("weather_trig") or {}).get(item) for _, _, t in RY], dtype=object)


V = {i: col(i) for i in F.NUM}
V["pcr_with"] = (V["pcr"] - 1.0) * dsign
V["pcr_chg30_with"] = V["pcr_chg30"] * dsign
V["basis_with"] = V["basis"] * dsign
V["rest_ratio"] = V["rest_opp_rs"] / V["rest_with_rs"]
V["fut_oi_chg5_abs"] = np.abs(V["fut_oi_chg5"])
for k in ("5", "15", "30"):
    V[f"oi_own_minus_other{k}"] = V[f"oi_own_chg{k}"] - V[f"oi_other_chg{k}"]

conds = []        # (name, mask)
QS = (0.15, 0.25, 0.33, 0.5, 0.67, 0.75, 0.85)
for it, x in V.items():
    ok = np.isfinite(x)
    for q in QS:
        thr = float(np.quantile(x[ok], q))
        conds.append((f"{it} < {thr:.6g} (q{int(q * 100)})", ok & (x < thr)))
        conds.append((f"{it} > {thr:.6g} (q{int(q * 100)})", ok & (x > thr)))
for it in ("fut_buildup", "fut_opp_q", "fut_opp_o"):
    c = cat(it)
    for v in sorted({z for z in c if isinstance(z, str)}):
        conds.append((f"{it} == {v}", c == v))
        conds.append((f"{it} != {v}", np.array([isinstance(z, str) and z != v for z in c])))
for name, blk, mir in S3.H:
    conds.append(("NAT " + name, F.mask(blk, RY)))
    conds.append(("NAT mirror of " + name, F.mask(mir, RY)))
n_single = len(conds)
allc = []
for name, m in conds:
    allc.append((name, "ALL", m))
    allc.append((name, "EXP", m & (mode == "EXP")))
    allc.append((name, "NORM", m & (mode == "NORM")))
names = [f"{a} [{b}]" for a, b, _ in allc]
M = np.stack([m for _, _, m in allc]).astype(float)          # C x n
# drop duplicates (identical masks) and empty masks
key = {}
keep = []
for i in range(len(M)):
    k = M[i].tobytes()
    if M[i].sum() >= 1 and k not in key:
        key[k] = i
        keep.append(i)
M = M[keep]
names = [names[i] for i in keep]
print(f"single conditions written: {n_single}; x 3 scopes = {len(allc)}; distinct non-empty masks: {len(M)}  [{time.time() - t0:.0f}s]")

K = M @ DI                                                   # blocked per day
nd = DI.sum(axis=0)
mu = (DI * ret[:, None]).sum(axis=0) / nd
var = np.array([ret[days == d].var(ddof=1) if (days == d).sum() > 1 else 0.0 for d in udays])
E = K @ mu
SD = np.sqrt((K * (1.0 - K / nd) * var).sum(axis=1))
blk = M.sum(axis=1)
ndays = (K > 0).sum(axis=1)


def score(r):
    s = M @ r
    w = M @ (r > 0).astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(SD > 0, (s - E) / SD, 0.0)
    bar = (blk >= 8) & (ndays >= 4) & (s < 0) & (w <= 0.35 * blk) & (z <= -1.645)
    return s, w, z, bar


s, w, z, bar = score(ret)
T = pd.DataFrame({"cond": names, "blk": blk.astype(int), "W": w.astype(int), "L": (blk - w).astype(int), "sum": s.round(1),
                  "mean": (s / blk).round(2), "days": ndays, "z": z.round(2), "bar": bar})
print(f"\nOBSERVED: conditions clearing the trade-level bar: {int(bar.sum())} of {len(M)};  best z {z.min():.2f}")
print(T.sort_values("z").head(40).to_string())

# ── chance: the same search on returns shuffled inside each day ──────────────────────────────────────────────────────
rng = np.random.default_rng(5)
R = 2000
cnt, zmin, zmin_bar = np.zeros(R, int), np.zeros(R), np.zeros(R)
idx_by_day = [np.where(days == d)[0] for d in udays]
for k in range(R):
    r = ret.copy()
    for ix in idx_by_day:
        r[ix] = ret[rng.permutation(ix)]
    s_, w_, z_, bar_ = score(r)
    cnt[k] = bar_.sum()
    zmin[k] = z_.min()
    zmin_bar[k] = z_[bar_].min() if bar_.any() else 0.0
print(f"\nCHANCE ({R} within-day shuffles of the returns, whole search repeated)  [{time.time() - t0:.0f}s]")
print(f"  conditions clearing the bar by chance: mean {cnt.mean():.1f}, median {np.median(cnt):.0f}, 5 %..95 % {np.quantile(cnt, .05):.0f}..{np.quantile(cnt, .95):.0f};"
      f"  observed {int(bar.sum())}  -> share of shuffles with at least as many: {float((cnt >= bar.sum()).mean()):.3f}")
print(f"  best z by chance: median {np.median(zmin):.2f}, 5 % {np.quantile(zmin, .05):.2f};  observed {z.min():.2f}  -> family-wise p {float((zmin <= z.min()).mean()):.3f}")
zb = z[bar].min() if bar.any() else 0.0
print(f"  best z among bar-clearing conditions: observed {zb:.2f}  -> family-wise p {float((zmin_bar <= zb).mean()):.3f}")
print(f"  share of shuffles in which AT LEAST ONE condition clears the bar: {float((cnt >= 1).mean()):.3f}")

# ── the survivors, with the exact shuffle p ──────────────────────────────────────────────────────────────────────────
S = T[T.bar].sort_values("z").copy()
ps = []
for i in S.index:
    ps.append(F.shuffle_p(days, ret, M[i] > 0))
S["p_shuffle"] = ps
print(f"\nbar-clearing conditions ({len(S)}), exact shuffle p:")
print(S.to_string())
T.to_csv("s04_grid.csv", index=False)
S.to_csv("s04_survivors.csv", index=False)
print(f"[{time.time() - t0:.0f}s]")
