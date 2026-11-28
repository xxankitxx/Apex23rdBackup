"""s09: how many flow vetoes clear the WHOLE bar of the brief (trade level AND account level) when there is nothing to
find?  And is what we observe more than that?

The search is the one of s04 (every flow item x 7 quantile cut-offs x 2 directions, the categorical items, the 44
natural conditions and their mirrors; each on all days, on expiry days only, on normal days only). The bar:
  trade level (c20_9y's own trades): >= 8 blocked on >= 4 days, blocked sum < 0, blocked winners <= 35 %, one-sided
                                     p <= 0.05 against random blocking inside the day;
  account level (the five live books, the veto on all of them): sum above the live account's, better on more days
                                     than worse.
Chance: the photographs are shuffled among the trigger moments of the same day (every condition sees the same
shuffle, every pool book at one moment gets the same photograph), and the whole search with both levels is repeated.

The account is simulated here by a small copy of apex/conductor/account_sim.simulate_day (first trigger wins, one
position, all-in in whole lots); the script first checks that the copy gives lab.account's numbers to the last digit.
"""
import time

import numpy as np
import pandas as pd

import flowlib as F
from flowlib import lab
import s03_hypotheses as S3
from apex import config

pd.set_option("display.width", 280)
pd.set_option("display.max_rows", 500)
t0 = time.time()
LOT, CAP0 = int(config.LOT_SIZE), float(config.START_CAPITAL)
B = lab.books_by_day()
DAYS = lab.DISCOVERY
POOL = F.LIVE

# ── the pool's trades, in the simulator's order ──────────────────────────────────────────────────────────────────────
P = []            # dict per pool trade
for di, day in enumerate(DAYS):
    lst = []
    for pi, b in enumerate(POOL):
        for t in (B[day].get(b) or {}).get("trades") or []:
            if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None:
                continue
            trig = float(t["trigger_t"] if t.get("trigger_t") is not None else t["t_in"])
            lst.append({"day": di, "trig": trig, "prio": pi, "book": b, "t_out": float(t["t_out"]), "entry": float(t["entry"]), "exit": float(t["exit"]),
                        "ret": float(t.get("ret_pct") or 0.0), "t": t, "exp": day in lab.EXPIRY})
    lst.sort(key=lambda x: (x["trig"], x["prio"]))
    P.extend(lst)
n = len(P)
day_of = np.array([p["day"] for p in P])
is_y = np.array([p["book"] == "c20_9y" for p in P])
exp = np.array([p["exp"] for p in P])
# moments: pool trades of one day that share the trigger second
mom = np.zeros(n, int)
k = -1
last = None
for i, p in enumerate(P):
    key = (p["day"], round(p["trig"]))
    if key != last:
        k += 1
        last = key
    mom[i] = k
n_mom = k + 1
rep = np.array([np.where(mom == j)[0][0] for j in range(n_mom)])          # the first (highest priority) trade of each moment
mom_day = day_of[rep]
print(f"pool trades {n}, of them c20_9y {int(is_y.sum())}; trigger moments {n_mom}  [{time.time() - t0:.0f}s]")
idx_day = [np.where(day_of == d)[0] for d in range(len(DAYS))]


def sim(blocked):
    """day results (%) of the account when blocked[i] is True for the pool trades to refuse."""
    out = np.zeros(len(DAYS))
    for d, ix in enumerate(idx_day):
        cap, held = CAP0, None
        for i in ix:
            p = P[i]
            if held is not None:
                if p["trig"] <= held[0]:
                    continue
                if p["trig"] < held[1] or (p["trig"] == held[1] and p["book"] == held[2]):
                    continue
                held = None
            if blocked[i]:
                continue
            lots = int(cap // (p["entry"] * LOT))
            if lots < 1:
                continue
            cap = round(cap + round((p["exit"] - p["entry"]) * lots * LOT, 2), 2)
            held = (p["trig"], p["t_out"], p["book"])
        out[d] = round(100.0 * (cap / CAP0 - 1.0), 3)
    return out


base_lab = lab.account()
base = sim(np.zeros(n, bool))
chk = max(abs(base[d] - base_lab[day]["ret_day_pct"]) for d, day in enumerate(DAYS))
print(f"copy of the simulator against lab.account, baseline: largest day difference {chk:.4f} %  (sum {base.sum():.1f})")
RW = [(DAYS[p["day"]], p["book"], p["t"]) for p in P]
for name, blk, mir in (S3.H[0], S3.H[13], S3.H[22]):
    mk = F.mask(blk, RW)
    a = sim(mk)
    b = lab.account(admit=F.admit_veto(blk))
    print(f"   check on '{name}': copy {a.sum():.1f}, lab.account {sum(b[d]['ret_day_pct'] for d in DAYS):.1f}, largest day difference "
          f"{max(abs(a[i] - b[d]['ret_day_pct']) for i, d in enumerate(DAYS)):.4f}")

# ── the conditions, as masks over the pool trades ────────────────────────────────────────────────────────────────────
dsign = np.array([F.D(p["t"]) for p in P])


def col(item):
    out = []
    for p in P:
        v = (p["t"].get("weather_trig") or {}).get(item)
        out.append(np.nan if v is None or isinstance(v, (str, bool)) else float(v))
    return np.array(out, float)


def cat(item):
    return np.array([(p["t"].get("weather_trig") or {}).get(item) for p in P], dtype=object)


V = {i: col(i) for i in F.NUM}
V["pcr_with"] = (V["pcr"] - 1.0) * dsign
V["pcr_chg30_with"] = V["pcr_chg30"] * dsign
V["basis_with"] = V["basis"] * dsign
V["rest_ratio"] = V["rest_opp_rs"] / V["rest_with_rs"]
V["fut_oi_chg5_abs"] = np.abs(V["fut_oi_chg5"])
for kk in ("5", "15", "30"):
    V[f"oi_own_minus_other{kk}"] = V[f"oi_own_chg{kk}"] - V[f"oi_other_chg{kk}"]
conds = []
for it, x in V.items():
    ok = np.isfinite(x)
    xy = x[is_y & ok]                                      # cut-offs from c20_9y's own trades, as in s04
    for q in (0.15, 0.25, 0.33, 0.5, 0.67, 0.75, 0.85):
        thr = float(np.quantile(xy, q))
        conds.append((f"{it} < {thr:.6g} (q{int(q * 100)})", ok & (x < thr)))
        conds.append((f"{it} > {thr:.6g} (q{int(q * 100)})", ok & (x > thr)))
for it in ("fut_buildup", "fut_opp_q", "fut_opp_o"):
    c = cat(it)
    for v in sorted({z for z in c if isinstance(z, str)}):
        conds.append((f"{it} == {v}", c == v))
        conds.append((f"{it} != {v}", np.array([isinstance(z, str) and z != v for z in c])))
for name, blk, mir in S3.H:
    conds.append(("NAT " + name, F.mask(blk, RW)))
    conds.append(("NAT mirror of " + name, F.mask(mir, RW)))
names, rows_ = [], []
for name, m in conds:
    for scope, sc in (("ALL", np.ones(n, bool)), ("EXP", exp), ("NORM", ~exp)):
        names.append(f"{name} [{scope}]")
        rows_.append(m & sc)
M = np.stack(rows_)
# one photograph per moment: the representative trade's
Mm = M[:, rep]                                             # C x moments
keep, seen = [], set()
for i in range(len(Mm)):
    kb = Mm[i].tobytes()
    if Mm[i].any() and kb not in seen:
        seen.add(kb)
        keep.append(i)
Mm = Mm[keep]
names = [names[i] for i in keep]
C = len(Mm)
print(f"distinct non-empty conditions: {C}  [{time.time() - t0:.0f}s]")

y_idx = np.where(is_y)[0]
ret_y = np.array([P[i]["ret"] for i in y_idx])
day_y = day_of[y_idx]
mom_y = mom[y_idx]
DI = np.stack([(day_y == d).astype(float) for d in range(len(DAYS))], axis=1)
nd = DI.sum(axis=0)
mu = (DI * ret_y[:, None]).sum(axis=0) / nd
var = np.array([ret_y[day_y == d].var(ddof=1) if (day_y == d).sum() > 1 else 0.0 for d in range(len(DAYS))])
win_y = (ret_y > 0).astype(float)


def evaluate(perm_mom):
    """perm_mom[j] = the moment whose photograph moment j gets. Returns the indices of the conditions that clear the
    trade-level bar, and for each its account record."""
    My = Mm[:, perm_mom[mom_y]].astype(float)               # C x 88
    blk = My.sum(axis=1)
    K = My @ DI
    s = My @ ret_y
    w = My @ win_y
    E = K @ mu
    SD = np.sqrt((K * (1.0 - K / nd) * var).sum(axis=1))
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(SD > 0, (s - E) / SD, 0.0)
    bar = (blk >= 8) & ((K > 0).sum(axis=1) >= 4) & (s < 0) & (w <= 0.35 * blk) & (z <= -1.645)
    out = []
    for ci in np.where(bar)[0]:
        res = sim(Mm[ci, perm_mom[mom]])
        diff = res - base
        out.append((ci, blk[ci], w[ci], s[ci], z[ci], diff.sum(), int((diff > 1e-9).sum()), int((diff < -1e-9).sum())))
    return out


ident = np.arange(n_mom)
obs = evaluate(ident)
O = pd.DataFrame([(names[c], int(b), int(w), round(s, 1), round(z, 2), round(d, 1), be, wo) for c, b, w, s, z, d, be, wo in obs],
                 columns=["cond", "blk", "W", "sum", "z", "acct_diff", "better", "worse"])
O["full_bar"] = (O.acct_diff > 0) & (O.better > O.worse)
print(f"\nOBSERVED: conditions clearing the trade-level bar {len(O)}; clearing the whole bar {int(O.full_bar.sum())}")
print(O.to_string())

rng = np.random.default_rng(3)
R = 400
mom_by_day = [np.where(mom_day == d)[0] for d in range(len(DAYS))]
n_trade, n_full, best_diff = np.zeros(R, int), np.zeros(R, int), np.zeros(R)
for r in range(R):
    pm = ident.copy()
    for ix in mom_by_day:
        pm[ix] = rng.permutation(ix)
    ev = evaluate(pm)
    n_trade[r] = len(ev)
    full = [e for e in ev if e[5] > 0 and e[6] > e[7]]
    n_full[r] = len(full)
    best_diff[r] = max((e[5] for e in full), default=0.0)
print(f"\nCHANCE ({R} shuffles of the photographs among the trigger moments of a day)  [{time.time() - t0:.0f}s]")
print(f"  conditions clearing the trade-level bar: mean {n_trade.mean():.1f}, median {np.median(n_trade):.0f}, 5..95 % {np.quantile(n_trade, .05):.0f}..{np.quantile(n_trade, .95):.0f}")
print(f"  conditions clearing the WHOLE bar:       mean {n_full.mean():.1f}, median {np.median(n_full):.0f}, 5..95 % {np.quantile(n_full, .05):.0f}..{np.quantile(n_full, .95):.0f};"
      f"  share of shuffles with at least one: {float((n_full >= 1).mean()):.3f}")
no = int(O.full_bar.sum())
print(f"  observed whole-bar count {no}: share of shuffles with at least as many {float((n_full >= no).mean()):.3f}")
bo = float(O.loc[O.full_bar, "acct_diff"].max()) if no else 0.0
print(f"  best account gain among whole-bar conditions: observed {bo:+.1f}; by chance median {np.median(best_diff):+.1f}, 75 % {np.quantile(best_diff, .75):+.1f}, "
      f"95 % {np.quantile(best_diff, .95):+.1f};  share of shuffles with a gain at least as big {float((best_diff >= bo).mean()):.3f}")

# ── the two candidates alone: the same shuffle, account level ────────────────────────────────────────────────────────
R2 = 1500
for label in ("NAT mirror of fut_opp q&o REFILLING [ALL]", "with_vol_share60 > 0.8326 (q85) [ALL]", "with_vol_share300 > 0.63458 (q67) [ALL]",
              "NAT mirror of pcr_chg30 against [ALL]"):
    if label not in names:
        print("not found:", label)
        continue
    ci = names.index(label)
    d0 = sim(Mm[ci, mom]) - base
    g = np.zeros(R2)
    bw = np.zeros(R2, bool)
    for r in range(R2):
        pm = ident.copy()
        for ix in mom_by_day:
            pm[ix] = rng.permutation(ix)
        dd = sim(Mm[ci, pm[mom]]) - base
        g[r] = dd.sum()
        bw[r] = (dd > 1e-9).sum() - (dd < -1e-9).sum() >= (d0 > 1e-9).sum() - (d0 < -1e-9).sum()
    print(f"{label}: account {d0.sum():+.1f} (better {int((d0 > 1e-9).sum())}, worse {int((d0 < -1e-9).sum())}); the same number of moments blocked at random: "
          f"mean {g.mean():+.1f}, median {np.median(g):+.1f}; share with a gain at least as big {float((g >= d0.sum()).mean()):.3f}; "
          f"share with gain as big AND better-minus-worse as big {float(((g >= d0.sum()) & bw).mean()):.3f}")
print(f"[{time.time() - t0:.0f}s]")
