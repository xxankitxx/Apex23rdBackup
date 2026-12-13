"""13 Dec, futures desk, step 5: is the futures order book leaning against the index as it nears a big option strike,
more than at a placebo level? Writes events_walls.parquet, state_walls.parquet; prints. --holdout adds held-back.

Levels at minute m (side = +1 above the forward, -1 below):
  real      cwall_K (largest call OI at or above F), pwall_K (largest put OI at or below F): always a multiple of 100
  round100  the nearest multiple of 100 beyond F on that side that is NOT the wall (a round number with less OI)
  half50    the nearest strike ending in 50 beyond F on that side (the same grid shifted by 50)
            (first version required the placebo to hold < 1/3 of the wall's OI: no multiple of 100 near the money ever
             did, so the condition was dropped and the OI at each level is printed instead)
Approach (same rule for all three): 0 < side x (L - F[m]) <= 25 points and side x (F[m] - F[m-10]) >= 5 points.
Futures book, read at m against its own level 30 to 11 minutes before (so the day's standing lean drops out):
  lean      = (fut_tbq - fut_tsq) / (fut_tbq + fut_tsq)                 all resting buy against all resting sell orders
  A_book    = -side x (lean[m] - mean lean[m-30..m-11])                 + = the book moved AGAINST the approach
  A_units   = -side x ((tbq - tsq)[m] - mean (tbq - tsq)[m-30..m-11])   the same in units of index
  A_top     = -side x (top[m] - mean top[m-30..m-11]), top = mean over the minute of (bidq - askq)/(bidq + askq), best level only
  A_flow    = -side x (fut_buy - fut_sell summed over m-4..m)           + = net aggressive futures flow against the approach
Outcome: rev_15 = -side x move_15 (+ = the forward turned away), broke_15 = the forward traded beyond L in the next 15 minutes.
    py -3.13 research/oiregime13dec/futures/s5_walls.py [--holdout]
"""
import os, sys
import numpy as np
import pandas as pd
import lib

HOLD = "--holdout" in sys.argv
NEAR, APPR = 25.0, 5.0
m = lib.load()
pos = pd.read_parquet(os.path.join(lib.HERE, "state_pos.parquet"))[["day", "minute", "nf_5", "gap_5", "gap_30"]]
m = m.merge(pos, on=["day", "minute"])
m["lean"] = (m.fut_tbq - m.fut_tsq) / (m.fut_tbq + m.fut_tsq)
m["net_rest"] = m.fut_tbq - m.fut_tsq
rows, tops = [], []
for day, q in m.groupby("day"):
    q = q.reset_index(drop=True)
    a = lib.aux(day)
    f = a["fut"]
    t = (f[:, 2] - f[:, 4]) / (f[:, 2] + f[:, 4])
    c = np.nancumsum(np.nan_to_num(t))
    n = np.cumsum(np.isfinite(t))
    idx = np.arange(0, 22501, 60)
    top = np.full(len(idx), np.nan)
    top[1:] = (c[idx[1:]] - c[idx[:-1]]) / np.maximum(n[idx[1:]] - n[idx[:-1]], 1)
    q["top"] = top
    tops.append(q[["day", "minute", "top"]])
    p = np.load(os.path.join(lib.OUT, f"panel_{day}.npz"), allow_pickle=True)
    K, oi = p["K"].astype(float), np.nan_to_num(p["oi"])
    F = q.F.values
    base = {c_: q[c_].shift(11).rolling(20, min_periods=10).mean().values for c_ in ("lean", "net_rest", "top")}
    fmax = q.F[::-1].rolling(15, min_periods=1).max()[::-1].shift(-1).values
    fmin = q.F[::-1].rolling(15, min_periods=1).min()[::-1].shift(-1).values
    for mi in range(31, 346):
        if not np.isfinite(F[mi]) or q.gap_30.iloc[mi]:
            continue
        for side, s, wk, woi in ((1, 0, q.cwall_K.iloc[mi], q.cwall_oi.iloc[mi]), (-1, 1, q.pwall_K.iloc[mi], q.pwall_oi.iloc[mi])):
            if not np.isfinite(wk) or side * (F[mi] - F[mi - 10]) < APPR:
                continue
            beyond = side * (K - F[mi]) > 0
            cands = {"real": wk}
            for nm, mod in (("round100", 0), ("half50", 50)):
                ok = beyond & (K % 100 == mod) & (K != wk)
                if ok.any():
                    cands[nm] = K[ok][np.argmin(np.abs(K[ok] - F[mi]))]
            for nm, L in cands.items():
                d = side * (L - F[mi])
                if not 0 < d <= NEAR:
                    continue
                j = int(np.where(K == L)[0][0]) if (K == L).any() else -1
                rows.append(dict(day=day, minute=mi, side=side, kind=nm, L=L, dist=d, wall_oi=woi, level_oi=oi[mi, j, s] if j >= 0 else np.nan,
                                 A_book=-side * (q.lean.iloc[mi] - base["lean"][mi]), A_units=-side * (q.net_rest.iloc[mi] - base["net_rest"][mi]),
                                 A_top=-side * (q.top.iloc[mi] - base["top"][mi]), A_flow=-side * q.nf_5.iloc[mi],
                                 rev_15=-side * q.move_15.iloc[mi], rev_30=-side * q.move_30.iloc[mi],
                                 broke_15=bool((fmax[mi] > L) if side > 0 else (fmin[mi] < L)),
                                 disc=bool(q.disc.iloc[mi]), expiry_day=bool(q.expiry_day.iloc[mi])))
E = pd.DataFrame(rows)
E["ratio"] = E.level_oi / E.wall_oi
E.to_parquet(os.path.join(lib.HERE, "events_walls.parquet"))
T = pd.concat(tops)
m = m.merge(T, on=["day", "minute"])
m[["day", "minute", "lean", "net_rest", "top"]].to_parquet(os.path.join(lib.HERE, "state_walls.parquet"))


def boot_diff(a, b, n=4000, seed=11):
    """a, b: per-day means (Series indexed by day, different day sets allowed). Day-bootstrap of mean(a) - mean(b)."""
    days = sorted(set(a.index) | set(b.index))
    r = np.random.default_rng(seed)
    out = []
    av, bv = a.reindex(days).values, b.reindex(days).values
    for _ in range(n):
        ix = r.integers(0, len(days), len(days))
        x, y = av[ix], bv[ix]
        if np.isfinite(x).sum() and np.isfinite(y).sum():
            out.append(np.nanmean(x) - np.nanmean(y))
    return float(np.nanmean(av) - np.nanmean(bv)), float(np.percentile(out, 5)), float(np.percentile(out, 95))


def report(lab, e):
    for ed, x in (("normal", e[~e.expiry_day]), ("expiry", e[e.expiry_day])):
        if x.empty:
            continue
        print(f"\n   -- {lab} {ed} days --")
        for sd, y in (("both sides", x), ("call wall (from below)", x[x.side > 0]), ("put wall (from above)", x[x.side < 0])):
            cnt = y.groupby("kind").agg(minutes=("day", "size"), days=("day", "nunique"), level_oi_M=("level_oi", lambda s: s.median() / 1e6), ratio=("ratio", "median"))
            print(f"   {sd}: " + "; ".join(f"{k} {int(r.minutes)} minutes on {int(r.days)} days (median OI at the level {r.level_oi_M:.1f} M = {100 * r.ratio:.0f} % of the wall)" for k, r in cnt.iterrows()))
            for c, unit in (("A_book", "lean"), ("A_units", "units"), ("A_top", "lean"), ("A_flow", "units"), ("rev_15", "pts"), ("rev_30", "pts"), ("broke_15", "share")):
                dm = {k: z.groupby("day")[c].mean() for k, z in y.assign(broke_15=y.broke_15.astype(float)).groupby("kind")}
                if "real" not in dm:
                    continue
                t = f"      {c:8s} real {dm['real'].mean():+10.3f}" if unit in ("lean", "share", "pts") else f"      {c:8s} real {dm['real'].mean():+10,.0f}"
                p, k, n = lib.sign_test(dm["real"])
                t += f" (days + {k}/{n} p={p:.2f})"
                for pl in ("round100", "half50"):
                    if pl in dm:
                        d0, lo, hi = boot_diff(dm["real"], dm[pl])
                        both = (dm["real"] - dm[pl]).dropna()
                        ps, ks, ns = lib.sign_test(both)
                        t += (f" | - {pl} {d0:+.3f} [{lo:+.3f},{hi:+.3f}]" if unit in ("lean", "share", "pts") else f" | - {pl} {d0:+,.0f} [{lo:+,.0f},{hi:+,.0f}]") + f" same-day {ks}/{ns} p={ps:.2f}"
                print(t)


print(f"approach minutes: {len(E)} (near <= {NEAR:.0f} points, moved >= {APPR:.0f} toward the level in 10 minutes)")
print("== futures book and flow at the approach: real wall against placebo levels. Differences are day-bootstrap 90 % intervals ==")
report("discovery", E[E.disc])
if HOLD:
    report("held-back", E[~E.disc])
