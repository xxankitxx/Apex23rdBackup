"""s13: THE BAR for the six sealed sessions (all six are normal days).

  1  how far a replay day is from the live day (parity_books.csv from s04): one book, and the DIFFERENCE of two books
  2  how often does a change with NO real effect pass docs/65's bar (sum up, better on at least as many days as
     worse) on six normal days? chance vetoes (re-dealt photographs) and placebo fillers (any shadow book in the slot)
  3  the same for the red team's bar: one-sided sign-flip p <= 0.05 on the six day differences, plus a margin
  4  the candidate's in-sample differences through both bars, and with its edge shrunk towards the placebo
"""
import itertools
import numpy as np
import pandas as pd
import rt, rt2
import lab

pd.set_option("display.width", 250)
DAYS = list(lab.DISCOVERY)
NORMAL = [d for d in DAYS if d not in lab.EXPIRY]
ni = [DAYS.index(d) for d in NORMAL]
SUB = np.array(list(itertools.combinations(range(len(NORMAL)), 6)))            # 84 ways to draw six of the nine normal days
SIGNS = ((np.arange(64)[:, None] >> np.arange(6)) & 1) * 2 - 1


def bars(Dn, margin=0.0):
    """Dn: systems x 9 normal-day differences. For every system, the share of the 84 six-day draws on which it passes
    (a) docs/65's bar, (b) one-sided sign-flip p <= 0.05, (c) that and the sum above `margin`; plus the six-day sums."""
    n = len(Dn)
    pa = np.zeros(n); pb = np.zeros(n); pc = np.zeros(n); sums = np.zeros((n, len(SUB)))
    for j, s in enumerate(SUB):
        d = Dn[:, s]
        tot = d.sum(1)
        better, worse = (d > 1e-9).sum(1), (d < -1e-9).sum(1)
        a = (tot > 0) & (better >= worse)
        flips = d @ SIGNS.T                                                      # n x 64
        p = (flips >= tot[:, None] - 1e-9).mean(1)
        b = (tot > 0) & (p <= 0.05)
        pa += a; pb += b; pc += b & (tot >= margin); sums[:, j] = tot
    return pa / len(SUB), pb / len(SUB), pc / len(SUB), sums


# 1. replay against live
P = pd.read_csv("parity_books.csv").dropna(subset=["live_capital_pct", "replay_capital_pct"])
P = P[~P.family.isin(["raw"])]
P["d"] = P.live_capital_pct - P.replay_capital_pct
ord_ = P[P.day != "2026-11-09"]
print("1. THE REPLAY AGAINST THE LIVE DAY (day result of a book, live minus replay, points)")
for lab_, g in (("all books, 11-13 Nov", ord_), ("all books, 9 Nov (the live engine froze at noon)", P[P.day == "2026-11-09"]),
                ("c20 family, 11-13 Nov", ord_[ord_.family == "c20"]), ("lvl + t28 families, 11-13 Nov", ord_[ord_.family.isin(["lvl", "t28"])]),
                ("spot family, 11-13 Nov", ord_[ord_.family == "spot"]), ("the live account, 11-13 Nov", ord_[ord_.book == "conductor"]),
                ("the live account, all four days", P[P.book == "conductor"])):
    if len(g):
        print(f"   {lab_:48s} n {len(g):3d}  root mean square {np.sqrt((g.d ** 2).mean()):6.2f}  median abs {g.d.abs().median():5.2f}  mean {g.d.mean():+6.2f}  "
              f"share of days where the SIGN of the day result differs {float(((g.live_capital_pct > 0) != (g.replay_capital_pct > 0)).mean()):.2f}")
for b in ("conductor", "c20_9y", "c20_9t", "lvl_trail_re", "t28_fill", "t28_dur20", "t28_gap", "orbfade", "spot_dc12_t12", "n02_ctl_mr", "n02_relax", "p02_top1"):
    g = P[P.book == b]
    if len(g):
        print(f"   {b:14s}", "  ".join(f"{r.day[5:]} live {r.live_capital_pct:+6.1f} replay {r.replay_capital_pct:+6.1f} (trades {int(r.live_n)}/{int(r.replay_n)}, matched {int(r.matched)})" for r in g.itertuples()))
# the difference of two books (what a paired comparison on a replay measures)
W = ord_.pivot_table(index="book", columns="day", values="d")
fam = ord_.drop_duplicates("book").set_index("book").family
pool = [b for b in lab.LIVE_POOL if b in W.index]
oth = [b for b in W.index if fam[b] in ("lvl", "t28", "spot", "fade_old", "gen2_n", "gen2_p", "gen2_s", "edge")]
dd = np.array([W.loc[a].values - W.loc[b].values for a in oth for b in pool]).ravel()
dd = dd[~np.isnan(dd)]
print(f"   the DIFFERENCE (shadow book minus a pool book), live against replay, 11-13 Nov: n {len(dd)}, root mean square {np.sqrt((dd ** 2).mean()):.2f}, median abs {np.median(np.abs(dd)):.2f}")
noise6 = float(np.sqrt((dd ** 2).mean()) * np.sqrt(6))
print(f"   over six days that is a noise of about {noise6:.0f} points (root mean square x sqrt 6) in the SUM of the day differences")

# 2-3. chance vetoes on six normal days
S = rt2.Space()
rng = np.random.default_rng(77)
groups = [g.index.to_numpy() for _k, g in S.ev.groupby([S.ev.day, S.ev_is9y], sort=False)]
allD = []
for it in range(6):
    perm = np.arange(len(S.ev))
    for g in groups:
        perm[g] = rng.permutation(g)
    acc = S.account_stats(S.Mev[:, perm][:, S.ev_of_row])
    allD.append(acc["diff"][:, ni])
Dv = np.vstack(allD)
chg = (np.abs(Dv) > 1e-9).sum(1)
print(f"\n2. CHANCE VETOES (photographs re-dealt inside the day; 6 re-deals x {len(S.conds)} conditions = {len(Dv)} systems), nine normal days")
print(f"   normal days a chance veto changes: median {np.median(chg):.0f}; sum of differences over the nine days: median {np.median(Dv.sum(1)):+.1f}, share > 0 {float((Dv.sum(1) > 0).mean()):.3f}")
pa, pb, pc, sums = bars(Dv, margin=30.0)
print(f"   passes docs/65's bar on six normal days: {pa.mean():.3f};  passes one-sided sign-flip p <= 0.05: {pb.mean():.3f};  that and sum >= +30: {pc.mean():.3f}")
print("   six-day sum of differences of a chance veto: quantiles", {q: round(float(np.quantile(sums, q)), 1) for q in (.05, .25, .5, .75, .9, .95, .99)})

# placebo fillers
try:
    Z = np.load("placebo_days.npz", allow_pickle=True)
    for nm in ("always", "vwap"):
        M = Z[nm][:, ni]
        pa, pb, pc, sums = bars(M, margin=30.0)
        print(f"\n   PLACEBO FILLERS, rule '{nm}' ({len(M)} shadow books in the candidate's filler slot, gain over the main family alone), nine normal days")
        print(f"   passes docs/65's bar on six normal days: {pa.mean():.3f};  one-sided sign-flip p <= 0.05: {pb.mean():.3f};  that and sum >= +30: {pc.mean():.3f}")
        print("   six-day sum of a placebo filler: quantiles", {q: round(float(np.quantile(sums, q)), 1) for q in (.05, .25, .5, .75, .9, .95, .99)})
    base, main, cand = Z["base"], Z["main"], Z["cand"]
    books = list(Z["books"])
    print("\n4. THE CANDIDATE, in-sample, through the bars (nine normal discovery days, 84 six-day draws)")
    for lab_, d in (("whole candidate vs today's account", cand - base), ("main family alone vs today's account", main - base), ("filler vs main family alone", cand - main)):
        dn = d[ni][None, :]
        pa, pb, pc, sums = bars(dn, margin=30.0)
        print(f"   {lab_:38s} normal-day differences {np.round(d[ni], 1).tolist()}  docs/65 bar {pa[0]:.2f}  sign-flip {pb[0]:.2f}  sign-flip and >= +30 {pc[0]:.2f}  six-day sum median {np.median(sums):+.1f}")
    # shrink: each day's filler gain = s x the chosen filler's + (1 - s) x a random placebo book's that day
    fi = books.index("lvl_trail_re")
    Mv = Z["vwap"][:, ni]
    rng = np.random.default_rng(5)
    print("   the filler's gain shrunk towards a random placebo book (s = share of the in-sample gain that is real):")
    for s in (1.0, 0.75, 0.5, 0.25, 0.0):
        sim = np.array([s * Mv[fi] + (1 - s) * Mv[rng.integers(0, len(Mv), 9), np.arange(9)] for _ in range(3000)])
        pa, pb, pc, sums = bars(sim, margin=30.0)
        print(f"     s {s:4.2f}: docs/65 bar {pa.mean():.3f}   sign-flip p <= 0.05 {pb.mean():.3f}   that and sum >= +30 {pc.mean():.3f}   six-day sum median {np.median(sums):+.1f}")
except FileNotFoundError:
    print("(run s11 first for the placebo fillers)")
