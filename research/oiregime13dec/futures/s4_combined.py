"""13 Dec, futures desk, step 4: the option book's delta beside the future. Do hurt option writers hedge in futures, and
does that carry the move on? Writes state_comb.parquet; prints. --holdout adds the held-back column.

Units: everything in UNITS OF INDEX (= rupees per index point); / 65 = futures lots.
  optD   = delta_call + delta_put      net delta of the option HOLDERS (the writers carry -optD). Modelled (Black-76).
  G      = gamma_call + gamma_put      units of delta the option book gains per index point. If the writers were all
                                       unhedged-short and hedged every point, they would have to BUY G units per point up.
  need_w = sum over the window of G[m-1] x (F[m] - F[m-1])        the hedge a fully hedging writer body would trade
  nf_w   = futures buy - sell (packet-signed), dOI_w = futures OI change
  flowD_w = (optD[m] - optD[m-w]) - need_w    the part of the option delta change that came from new/closed contracts
  pos_w  = sign(dP_w) x dOI_w on 5-minute blocks summed (long-initiated OI change minus short-initiated), units
  comb_w = flowD_w + pos_w             the "combined position" taken from the initiators' side (assumption: the option
                                       holder is the initiator; the tape cannot say who is who)
Hurt event (15-minute grid, minute 15, 30, ...): s = sign(F[m] - F[m-15]), |F[m] - F[m-15]| >= 20 points (the discovery
median of that move), hurt = s x pain_slope[m] > 0 (the writers as a body lose if the index settles further that way).
fut_with = s x nf_15 > 0, fresh = dOI_15 > 0. Outcome cont_h = s x move_h.
Price-only baseline for hurt: trend = s x (F[m-15] - F at 09:16) > 0 (the move goes the way the day already went).
    py -3.13 research/oiregime13dec/futures/s4_combined.py [--holdout]
"""
import os, sys
import numpy as np
import pandas as pd
import lib

HOLD = "--holdout" in sys.argv
MOVE = 20.0
m = lib.load()
pos = pd.read_parquet(os.path.join(lib.HERE, "state_pos.parquet"))
m = m.merge(pos[["day", "minute", "nf_5", "nf_15", "nf_30", "dOI_5", "dOI_15", "dOI_30", "dP_5", "gap_5", "gap_15", "gap_30"]], on=["day", "minute"])
m["optD"] = m.delta_call + m.delta_put
m["G"] = m.gamma_call + m.gamma_put
g = m.groupby("day")
m["dF1"] = g.F.diff()
m["need1"] = g.G.shift(1) * m.dF1
m["nf1"] = (m.fut_buy - m.fut_sell).where(~m.after_gap)
m["pos5"] = np.where((m.minute % 5 == 0) & ~m.gap_5, np.sign(m.dP_5) * m.dOI_5, 0.0)
for w in (5, 15, 30):
    m[f"dF_{w}"] = m.F - g.F.shift(w)
    m[f"need_{w}"] = m.need1.groupby(m.day).transform(lambda x: x.rolling(w, min_periods=w).sum())
    m[f"flowD_{w}"] = (m.optD - g.optD.shift(w)) - m[f"need_{w}"]
    m[f"pos_{w}"] = m.pos5.groupby(m.day).transform(lambda x: x.rolling(w, min_periods=w).sum())
    m[f"comb_{w}"] = m[f"flowD_{w}"] + m[f"pos_{w}"]
core = (m.minute >= 10) & (m.minute <= 370) & ~m.after_gap
cols = ["disc", "expiry_day"]
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 99)


def both(f):
    for lab, sel in (("discovery", m.disc), ("held-back", ~m.disc)):
        if lab == "held-back" and not HOLD:
            continue
        f(lab, sel)


# ── 1 sizes ──
def sizes(lab, sel):
    q = m[core & sel]
    d = q.groupby("day").agg(ed=("expiry_day", "first"), optD=("optD", "median"), G=("G", "median"), fut_oi=("fut_oi", "median"),
                             need=("need1", lambda s: s.abs().sum()), nfabs=("nf1", lambda s: s.abs().sum()), vol=("fut_vol", "sum"),
                             path=("dF1", lambda s: s.abs().sum()), ps=("pain_slope", "median"))
    d["vol_per_pt"] = d.vol / d.path
    d["hedge_cap"] = d.vol / d.need            # if EVERY futures contract traded were a writer's hedge
    d["net_cap"] = d.nfabs / d.need
    for ed, x in (("normal", d[~d.ed]), ("expiry", d[d.ed])):
        print(f"   {lab:9s} {ed:6s} days {len(x):2d}: |optD| median {x.optD.abs().median() / 1e6:5.1f} M units ({x.optD.abs().median() / 65 / 1e3:,.0f} k lots) | "
              f"G {x.G.median() / 1e3:5.0f} k units a point ({x.G.median() / 65:,.0f} lots) | futures OI {x.fut_oi.median() / 1e6:.1f} M | "
              f"futures volume per point of path {x.vol_per_pt.median():,.0f} units | all futures volume / hedge need {100 * x.hedge_cap.median():.1f} % "
              f"(max day {100 * x.hedge_cap.max():.1f} %) | net signed flow / need {100 * x.net_cap.median():.2f} %")


print("== 1. sizes: the option book against the future ==")
both(sizes)


# ── 2 does futures flow per point rise when the option book's gamma is larger? ──
def inter(sel, shuffle=False, seed=0):
    days = sorted(m.day[sel].unique())
    rng = np.random.default_rng(seed)
    piv = m.pivot(index="minute", columns="day", values="G")
    out = {}
    for i, d in enumerate(days):
        q = m[sel & (m.day == d) & (m.minute % 5 == 0)]
        other = days[(i + 1 + rng.integers(0, len(days) - 1)) % len(days)]
        G = piv[other].reindex(q.minute).values if shuffle else q.G.values
        Gr = G / np.nanmean(G) - 1.0
        A = np.column_stack([q.dF_5.values, Gr * q.dF_5.values, np.ones(len(q))])
        y = q.nf_5.values
        ok = np.isfinite(A).all(1) & np.isfinite(y) & ~q.gap_5.values
        if ok.sum() < 30:
            continue
        b, *_ = np.linalg.lstsq(A[ok], y[ok], rcond=None)
        out[d] = (b[0], b[1], np.nanmedian(q.G.values))
    return pd.DataFrame(out, index=["b", "c", "G"]).T


def t2(lab, sel):
    for ed, es in (("normal", ~m.expiry_day), ("expiry", m.expiry_day)):
        r = inter(core & sel & es)
        if len(r) < 3:
            continue
        pl = np.array([inter(core & sel & es, shuffle=True, seed=s).c.mean() for s in range(20)])
        p, k, n = lib.sign_test(r.c)
        from scipy.stats import spearmanr
        rho = spearmanr(r.b, r.G)
        print(f"   {lab:9s} {ed:6s}: flow per point b median {r.b.median():,.0f} units; b / G median {100 * (r.b / r.G).median():.2f} % | "
              f"gamma interaction c mean {r.c.mean():,.0f} [{lib.boot_days(r.c.values)[1]:,.0f},{lib.boot_days(r.c.values)[2]:,.0f}] +{k}/{n} p={p:.2f} | "
              f"placebo (another day's gamma) mean {pl.mean():,.0f} sd {pl.std():,.0f} | across days Spearman(b, G) {rho.statistic:+.2f} p={rho.pvalue:.2f}")


print("\n== 2. net futures flow per index point, nf_5 = a + b dF_5 + c (G / mean G of the day - 1) dF_5 ==")
both(t2)

# ── 3 hurt writers, futures with the move, continuation ──
ev = m[(m.minute % 15 == 0) & (m.minute >= 15) & (m.minute <= 345) & ~m.gap_15 & (m.dF_15.abs() >= MOVE)].copy()
ev["s"] = np.sign(ev.dF_15)
ev["hurt"] = ev.s * ev.pain_slope > 0
ev["fut_with"] = ev.s * ev.nf_15 > 0
ev["fresh"] = ev.dOI_15 > 0
ev["cont_15"] = ev.s * ev.move_15
ev["cont_30"] = ev.s * ev.move_30
fo = m[m.minute == 1].set_index("day").F
ev["trend"] = ev.s * ((ev.F - ev.dF_15) - ev.day.map(fo)) > 0          # price-only baseline: the move goes with the day so far
ev["need_share"] = (ev.s * ev.nf_15) / (ev.s * ev.need_15)
rng = np.random.default_rng(5)
dl = sorted(m.day.unique())
ps_piv = m.pivot(index="minute", columns="day", values="pain_slope")


def cell(q, col):
    pdm = q.groupby("day")[col].mean()
    return f"{q[col].mean():+6.1f} (events {len(q):3d}, days {len(pdm):2d}, day-mean {lib.fmt(lib.boot_days(pdm.values))}, win {100 * (q[col] > 0).mean():.0f} %)"


def t3(lab, sel):
    for ed, es in (("normal", ~ev.expiry_day), ("expiry", ev.expiry_day)):
        q = ev[(ev.disc if lab == "discovery" else ~ev.disc) & es]
        if len(q) < 5:
            continue
        print(f"   -- {lab} {ed}: {len(q)} moves of >= {MOVE:.0f} points in 15 minutes on {q.day.nunique()} days; hurt {int(q.hurt.sum())}, futures with the move {int(q.fut_with.sum())}")
        print(f"      net futures flow in the move's direction as a share of the hedge need: median {100 * q.need_share.median():.2f} %, hurt {100 * q[q.hurt].need_share.median():.2f} %, not hurt {100 * q[~q.hurt].need_share.median():.2f} %")
        print(f"      share of events with futures flow WITH the move: hurt {100 * q[q.hurt].fut_with.mean():.0f} %, not hurt {100 * q[~q.hurt].fut_with.mean():.0f} % | fresh OI: hurt {100 * q[q.hurt].fresh.mean():.0f} %, not hurt {100 * q[~q.hurt].fresh.mean():.0f} %")
        for h in ("cont_15", "cont_30"):
            print(f"      {h}: all            {cell(q, h)}")
            print(f"      {h}: hurt           {cell(q[q.hurt], h)}")
            print(f"      {h}: not hurt       {cell(q[~q.hurt], h)}")
            print(f"      {h}: hurt, fut with {cell(q[q.hurt & q.fut_with], h)}")
            print(f"      {h}: hurt, fut agst {cell(q[q.hurt & ~q.fut_with], h)}")
            print(f"      {h}: hurt, with+fresh {cell(q[q.hurt & q.fut_with & q.fresh], h)}")
            print(f"      {h}: not hurt, with {cell(q[~q.hurt & q.fut_with], h)}")
            for a_, b_, nm in ((True, True, "hurt, with the day "), (True, False, "hurt, against day  "), (False, True, "not hurt, with day "), (False, False, "not hurt, agst day ")):
                print(f"      {h}: {nm} {cell(q[(q.hurt == a_) & (q.trend == b_)], h)}")
            print(f"      {h}: price-only baseline: with the day {q[q.trend][h].mean():+.1f} (n {int(q.trend.sum())}) against the day {q[~q.trend][h].mean():+.1f} (n {int((~q.trend).sum())}); hurt and with-the-day agree on {100 * (q.hurt == q.trend).mean():.0f} % of events")
            # paired per-day difference hurt - not hurt, and with - against inside hurt
            a = q[q.hurt].groupby("day")[h].mean()
            b = q[~q.hurt].groupby("day")[h].mean()
            d1 = (a - b).dropna()
            a2 = q[q.hurt & q.fut_with].groupby("day")[h].mean()
            b2 = q[q.hurt & ~q.fut_with].groupby("day")[h].mean()
            d2 = (a2 - b2).dropna()
            print(f"      {h}: same-day difference hurt - not hurt {lib.fmt(lib.boot_days(d1.values))} sign p={lib.sign_test(d1)[0]:.2f} | inside hurt, with - against {lib.fmt(lib.boot_days(d2.values))} sign p={lib.sign_test(d2)[0]:.2f}")
            # placebo: pain_slope sign from another day at the same minute
            dif = []
            for s_ in range(200):
                perm = {d: dl[(i + 1 + rng.integers(0, len(dl) - 1)) % len(dl)] for i, d in enumerate(dl)}
                psx = np.array([ps_piv.at[mi, perm[d]] for d, mi in zip(q.day, q.minute)])
                hh = q.s.values * psx > 0
                if hh.sum() > 3 and (~hh).sum() > 3:
                    dif.append(q[h].values[hh].mean() - q[h].values[~hh].mean())
            real = q[q.hurt][h].mean() - q[~q.hurt][h].mean()
            print(f"      {h}: event-level hurt - not hurt {real:+.1f}; placebo (another day's pain_slope, 200 draws) mean {np.mean(dif):+.1f} sd {np.std(dif):.1f}")


print("\n== 3. after a 15-minute move of >= 20 points: are the writers hurt, do futures go with it, does it carry on? (points, F) ==")
both(t3)


# ── 4 the combined initiator position and what follows ──
def t4(lab, sel):
    for ed, es in (("normal", ~m.expiry_day), ("expiry", m.expiry_day)):
        q = m[core & sel & es & (m.minute % 30 == 0) & (m.minute >= 30) & (m.minute <= 330) & ~m.gap_30]
        if q.day.nunique() < 3:
            continue
        print(f"   {lab:9s} {ed:6s}: 30-minute blocks {len(q)} on {q.day.nunique()} days; median |flowD_30| {q.flowD_30.abs().median() / 1e3:,.0f} k units, median |pos_30| {q.pos_30.abs().median() / 1e3:,.0f} k, "
              f"median |need_30| {q.need_30.abs().median() / 1e3:,.0f} k")
        for c in ("flowD_30", "pos_30", "comb_30"):
            x = q.assign(v=np.sign(q[c]) * q.move_30)
            pdm = x.groupby("day").v.mean()
            p, k, n = lib.sign_test(pdm)
            print(f"      sign({c}) x move_30: {lib.fmt(lib.boot_days(pdm.values))} points, days + {k}/{n} p={p:.2f}; same-sign as the move that built it {100 * (np.sign(q[c]) == np.sign(q.dF_30)).mean():.0f} %")


print("\n== 4. the combined initiator position (option delta from new contracts + initiative-signed futures OI) and the next 30 minutes ==")
both(t4)

m[["day", "minute", "optD", "G", "need_15", "flowD_15", "pos_15", "comb_15", "need_30", "flowD_30", "pos_30", "comb_30", "dF_15", "dF_30"]].to_parquet(os.path.join(lib.HERE, "state_comb.parquet"))
