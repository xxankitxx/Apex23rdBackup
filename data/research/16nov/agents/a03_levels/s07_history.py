"""s07: INDEPENDENT history check of the two leads, on the 1-minute four-year lab of 14 Nov (docs/58):
data/research/14nov/work/h1/four_years.parquet = the champion's pattern on 1-minute bars, one row per trade
(normal days: the pullback, variant 'hl' / 'closes'; expiry days: the range break, 'exp_brk'), model option.

ONLY sessions BEFORE 19 Oct 2026 are read (a parquet row filter): nothing from the discovery window, and nothing from
the six sealed sessions, ever enters this process.

Lead 1 (normal days): a pullback trade WITH the opening gap loses, AGAINST the gap wins.
Lead 2 (expiry days): an entry with the day's extreme closer than half the +10 % move loses."""
import os
import numpy as np
import pandas as pd

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
W = r"D:\ApexOptions\data\research\14nov\work\h1"
CUT = "2026-10-19"
flt = [("day", "<", CUT)]
T = pd.read_parquet(os.path.join(W, "four_years.parquet"), filters=flt)
fut = pd.read_parquet(os.path.join(W, "fut.parquet"), filters=flt, columns=["ts", "o", "h", "l", "c", "day"])
spot = pd.read_parquet(os.path.join(W, "spot.parquet"), filters=flt)
assert T.day.max() < CUT and fut.day.max() < CUT and spot.day.max() < CUT
print("trades", len(T), "sessions", T.day.nunique(), "from", T.day.min(), "to", T.day.max())
print(T.groupby(["variant", "model"]).agg(n=("ret", "size"), days=("day", "nunique"), win=("ret", lambda s: round(100 * (s > 0).mean())), mean=("ret", "mean")).round(2))

fut = fut.drop_duplicates(["day", "ts"]).sort_values(["day", "ts"])
spot = spot.drop_duplicates(["day", "ts"]).sort_values(["day", "ts"])
fut["b"] = (fut.ts.str[11:13].astype(int) * 60 + fut.ts.str[14:16].astype(int)) - 555
spot["b"] = (spot.ts.str[11:13].astype(int) * 60 + spot.ts.str[14:16].astype(int)) - 555
fut = fut[(fut.b >= 0) & (fut.b < 375)]
spot = spot[(spot.b >= 0) & (spot.b < 375)]
days = sorted(fut.day.unique())
di = {d: i for i, d in enumerate(days)}
NB = 375
Cc = np.full((len(days), NB), np.nan); Hh = np.full((len(days), NB), np.nan); Ll = np.full((len(days), NB), np.nan)
r_ = fut.day.map(di).to_numpy(); b_ = fut.b.to_numpy()
Cc[r_, b_] = fut.c.to_numpy(float); Hh[r_, b_] = fut.h.to_numpy(float); Ll[r_, b_] = fut.l.to_numpy(float)
Cc = pd.DataFrame(Cc).ffill(axis=1).bfill(axis=1).to_numpy()
Hh = np.where(np.isfinite(Hh), Hh, Cc); Ll = np.where(np.isfinite(Ll), Ll, Cc)
RH = np.maximum.accumulate(Hh, axis=1); RL = np.minimum.accumulate(Ll, axis=1)        # the day's high / low so far
s_first = spot[spot.b <= 10].groupby("day").c.first()          # first spot print within ten minutes of the open
s_close = spot.groupby("day").c.last()
gap_day = {}
for i, d in enumerate(days):
    if i and d in s_first.index and days[i - 1] in s_close.index:
        gap_day[d] = float(s_first[d] - s_close[days[i - 1]])

T = T[T.day.isin(di)].copy()
ri = T.day.map(di).to_numpy(); bi = np.clip(T.b_in.to_numpy(int) - 1, 0, NB - 1)      # the signal bar (decision at its close)
sg = np.where(T.side == "CE", 1.0, -1.0)
px = Cc[ri, bi]
T["px"] = px
T["ext_ahead"] = np.where(sg > 0, RH[ri, bi] - px, px - RL[ri, bi])
g = T.day.map(gap_day).to_numpy(float)
T["gap"] = g * sg
T["gap_pct"] = 100 * T["gap"] / T["px"]
T["year"] = T.day.str[:4]
T["half"] = np.where(T.day < "2025-01-01", "2022-24", "2025-26")
X = T
rng = np.random.default_rng(7)


def perm_matrix(sub, n=2000):
    r = sub.ret.to_numpy(float)
    R = np.empty((len(r), n))
    for idx in sub.groupby("day").indices.values():
        idx = np.asarray(idx)
        if len(idx) == 1:
            R[idx, :] = r[idx][:, None]
            continue
        order = np.argsort(rng.random((len(idx), n)), axis=0)
        R[idx, :] = r[idx][order]
    return R


def show(sub, name, mask, R):
    m = np.asarray(mask, bool)
    a, k = sub[m], sub[~m]
    if len(a) == 0:
        print(f"  {name:42s} blocks 0"); return
    dd = sub.assign(blk=m).groupby(["day", "blk"]).ret.mean().unstack("blk").dropna()
    wins = int((dd[False] > dd[True]).sum()) if len(dd) else 0
    S = m.astype(float) @ R
    p = float((S <= a.ret.sum() + 1e-9).mean())
    print(f"  {name:42s} blocks {len(a):5d} of {len(sub):5d} on {a.day.nunique():4d} days | blocked: win {100 * (a.ret > 0).mean():3.0f} % mean {a.ret.mean():+6.2f} "
          f"sum {a.ret.sum():+8.0f} | kept: win {100 * (k.ret > 0).mean():3.0f} % mean {k.ret.mean():+6.2f} | days with both: kept better on {wins} of {len(dd)} "
          f"| shuffle p {p:.3f}")


for var, nm in (("hl", "NORMAL days, the pullback (1-minute high/low version), model option"),
                ("closes", "NORMAL days, the pullback on 1-minute closes, model option")):
    N = X[(X.variant == var) & (X.model) & (X.dte > 0) & X.gap.notna()].reset_index(drop=True)
    R = perm_matrix(N)
    print(f"\n=== {nm}: {len(N)} trades on {N.day.nunique()} sessions, win {100 * (N.ret > 0).mean():.0f} %, mean {N.ret.mean():+.2f} %")
    show(N, "WITH the gap (gap > 0)", N.gap > 0, R)
    show(N, "AGAINST the gap (gap < 0)", N.gap < 0, R)
    for c in (20, 50, 80, 120):
        show(N, f"with the gap, gap > {c} pts", N.gap > c, R)
    for c in (0.1, 0.2, 0.4):
        show(N, f"with the gap, gap > {c} % of spot", N.gap_pct > c, R)
    for h in ("2022-24", "2025-26"):
        show(N, f"{h}: WITH the gap", (N.gap > 0) & (N.half == h), R)
    for y in sorted(N.year.unique()):
        show(N, f"{y}: WITH the gap", (N.gap > 0) & (N.year == y), R)
        S = N[N.year == y]
        print(f"      {y}: with-gap mean {S[S.gap > 0].ret.mean():+.2f} (n {int((S.gap > 0).sum())}), against-gap mean {S[S.gap < 0].ret.mean():+.2f} (n {int((S.gap < 0).sum())})")
    S = N[N.day >= "2025-10-01"].copy()
    S["q"] = S.day.str[:7]
    print("  last twelve months before the window, by month: with-gap mean / against-gap mean (n with / n against)")
    print("   " + "  ".join(f"{q[2:]}: {g_[g_.gap > 0].ret.mean():+.1f}/{g_[g_.gap < 0].ret.mean():+.1f} ({(g_.gap > 0).sum()}/{(g_.gap < 0).sum()})" for q, g_ in S.groupby("q")))

Rr = X[(X.variant == "hl") & (~X.model) & (X.dte > 0) & X.gap.notna()].reset_index(drop=True)
if len(Rr):
    R = perm_matrix(Rr)
    print(f"\n=== NORMAL days, REAL option bars: {len(Rr)} trades on {Rr.day.nunique()} sessions ({Rr.day.min()} to {Rr.day.max()}), win {100 * (Rr.ret > 0).mean():.0f} %, mean {Rr.ret.mean():+.2f} %")
    show(Rr, "WITH the gap (gap > 0)", Rr.gap > 0, R)
    show(Rr, "with the gap, gap > 50 pts", Rr.gap > 50, R)

E = X[(X.variant == "exp_brk") & (X.model) & (X.dte == 0)].reset_index(drop=True)
E["x10"] = E.ext_ahead / (0.10 * E.e / 0.65)
R = perm_matrix(E)
print(f"\n=== EXPIRY days, the range break on 1-minute closes, model option: {len(E)} trades on {E.day.nunique()} sessions, win {100 * (E.ret > 0).mean():.0f} %, "
      f"mean {E.ret.mean():+.2f} %   (docs/58: 1-minute bars are a poor judge of expiry-day breakouts)")
for c in (0.3, 0.5, 0.7, 1.0, 2.0):
    show(E, f"room to day extreme < {c} x the +10 % move", E.x10 < c, R)
for c in (2, 5, 10):
    show(E, f"room to day extreme < {c} pts", E.ext_ahead < c, R)
show(E, "expiry: WITH the gap", E.gap > 0, R)
Nn = X[(X.variant == "hl") & (X.model) & (X.dte > 0)].reset_index(drop=True)
Nn["x10"] = Nn.ext_ahead / (0.10 * Nn.e / 0.55)
R = perm_matrix(Nn)
print("\n=== NORMAL days, room to the day's extreme (pullback, model option)")
for c in (0.3, 0.5, 0.7, 1.0, 2.0):
    show(Nn, f"room to day extreme < {c} x the +10 % move", Nn.x10 < c, R)
