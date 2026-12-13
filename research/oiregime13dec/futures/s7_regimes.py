"""13 Dec, futures desk, step 7: causal positioning regimes in the futures language, every day; what the index did in and
after each. Writes labels.parquet, episodes.csv; prints. --holdout adds the held-back column (thresholds come from
discovery days only and are printed).

At minute m, over the 30 minutes ending at m (all known at m):
  dP  = fut_ltp[m] - fut_ltp[m-30]      dOI = fut_oi[m] - fut_oi[m-30]      nf = sum(fut_buy - fut_sell)
  thP = median |dP|, thO = median |dOI| over discovery normal-day minutes (frozen numbers printed below)
  FL  fresh longs driving      dP >= +thP, dOI >= +thO, nf > 0
  SC  short-covering rally     dP >= +thP, dOI <= -thO, nf > 0
  FS  fresh shorts pressing    dP <= -thP, dOI >= +thO, nf < 0
  LL  long liquidation         dP <= -thP, dOI <= -thO, nf < 0
  TW  two-way / arbitrage only |dP| < thP, |dOI| >= thO          (open interest moves, price does not)
  --  none of these (quiet, or price and OI moved but the signed flow disagreed, or a feed gap in the window)
Episode: a stretch with the same label, gaps of up to 5 minutes bridged; onset = its first minute (causal), duration is
known only afterwards. Direction s = +1 for FL, SC; -1 for FS, LL. Outcomes at the onset: s x move_h (points of F).
Baselines: UP / DN = the same price rule with no OI or flow condition (price only); OI placebo = dOI taken from another
day at the same minute.
    py -3.13 research/oiregime13dec/futures/s7_regimes.py [--holdout]
"""
import os, sys
import numpy as np
import pandas as pd
import lib

HOLD = "--holdout" in sys.argv
W, BRIDGE = 30, 5
m = lib.load()
pos = pd.read_parquet(os.path.join(lib.HERE, "state_pos.parquet"))
m = m.merge(pos.drop(columns=["fut_oi"]), on=["day", "minute"])
for f, cs in (("state_basis.parquet", None), ("state_comb.parquet", ["day", "minute", "optD", "G", "need_30", "flowD_30", "comb_30", "dF_15"]),
              ("state_walls.parquet", None)):
    x = pd.read_parquet(os.path.join(lib.HERE, f))
    m = m.merge(x if cs is None else x[cs], on=["day", "minute"], how="left")

dn = m[m.disc & ~m.expiry_day & ~m.gap_30 & (m.minute >= W)]
thP, thO = float(dn.dP_30.abs().median()), float(dn.dOI_30.abs().median())
print(f"frozen thresholds from {dn.day.nunique()} discovery normal days: thP = {thP:.1f} points, thO = {thO:,.0f} units ({thO / 65:,.0f} lots, {thO * dn.P.median() / 1e7:,.0f} crore)")


def label(dP, dOI, nf, gap):
    up, dnn = dP >= thP, dP <= -thP
    add, cut = dOI >= thO, dOI <= -thO
    lab = np.select([up & add & (nf > 0), up & cut & (nf > 0), dnn & add & (nf < 0), dnn & cut & (nf < 0), (dP.abs() < thP) & (add | cut)],
                    ["FL", "SC", "FS", "LL", "TW"], "--")
    lab[gap.values | dP.isna().values | dOI.isna().values] = "--"
    return lab


m["regime"] = label(m.dP_30, m.dOI_30, m.nf_30, m.gap_30)
m["px_only"] = np.select([(m.dP_30 >= thP) & ~m.gap_30, (m.dP_30 <= -thP) & ~m.gap_30], ["UP", "DN"], "--")
m["unconfirmed"] = (m.regime == "--") & (m.dP_30.abs() >= thP) & (m.dOI_30.abs() >= thO) & ~m.gap_30
DIR = {"FL": 1, "SC": 1, "FS": -1, "LL": -1, "UP": 1, "DN": -1, "TW": 0}


def episodes(q, col):
    """q: one day's rows in minute order. Returns list of (label, onset, end) with gaps <= BRIDGE bridged."""
    lab = q[col].values
    mins = q.minute.values
    out = []
    cur = None
    for i, l in enumerate(lab):
        if l == "--":
            continue
        if cur and cur[0] == l and mins[i] - cur[2] <= BRIDGE + 1:
            cur[2] = mins[i]
        else:
            if cur:
                out.append(tuple(cur))
            cur = [l, mins[i], mins[i]]
    if cur:
        out.append(tuple(cur))
    return out


def build(col):
    rows = []
    for d, q in m.groupby("day"):
        q = q.sort_values("minute")
        qi = q.set_index("minute")
        for l, a, b in episodes(q, col):
            r = qi.loc[a]
            s = DIR[l]
            e = qi.loc[b]
            rows.append(dict(day=d, disc=bool(r.disc), expiry_day=bool(r.expiry_day), roll_week=bool(r.roll_week), regime=l, onset=int(a), end=int(b),
                             dur=int(b - a + 1), time=f"{9 + (15 + a) // 60:02d}:{(15 + a) % 60:02d}", F=r.F, dP_30=r.dP_30, dOI_30=r.dOI_30,
                             notional_cr=r.dOI_30 * r.P / 1e7, nf_30=r.nf_30, mis=r.mis, optD_M=r.optD / 1e6, pain_slope_M=r.pain_slope / 1e6,
                             in_move=(s if s else 1) * (e.F - r.F),
                             **{f"c{h}": (s if s else np.nan) * r[f"move_{h}"] for h in (5, 15, 30, 60)},
                             **{f"abs{h}": abs(r[f"move_{h}"]) for h in (15, 30)}, range_30=r.range_30, eff_30=r.eff_30))
    return pd.DataFrame(rows)


E = build("regime")
B = build("px_only")
m["onset"] = False
key = set(zip(E.day, E.onset))
m["onset"] = [(d, mi) in key for d, mi in zip(m.day, m.minute)]
E.to_csv(os.path.join(lib.HERE, "episodes.csv"), index=False)

# ── labels.parquet ──
m["notional_30"] = m.dOI_30 * m.P
m["hurt_dir"] = np.where((m.dF_15.abs() >= 20) & (np.sign(m.dF_15) * m.pain_slope > 0), np.sign(m.dF_15), 0.0)
m["sub_carry"] = m.mis
lab_cols = ["day", "minute", "disc", "expiry_day", "roll_week", "P", "fut_oi", "dP_5", "dOI_5", "nf_5", "cls_5", "dP_30", "dOI_30", "nf_30", "notional_30",
            "cumLB", "cumSC", "cumSB", "cumLU", "long_net", "short_net", "pos_net", "basis_l", "fair", "mis", "bdev", "syn_mis", "calend", "cdev",
            "optD", "G", "need_30", "flowD_30", "comb_30", "lean", "net_rest", "top", "hurt_dir", "regime", "px_only", "unconfirmed", "onset"]
m[lab_cols].rename(columns={"basis_l": "basis"}).to_parquet(os.path.join(lib.HERE, "labels.parquet"))

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 400)


def share(lab, sel):
    q = m[sel & (m.minute >= W)]
    for ed, x in (("normal", q[~q.expiry_day & ~q.roll_week]), ("normal, roll week", q[~q.expiry_day & q.roll_week]), ("expiry", q[q.expiry_day])):
        if x.empty:
            continue
        vc = x.regime.value_counts(normalize=True)
        print(f"   {lab:9s} {ed:17s} days {x.day.nunique():2d}: " + "  ".join(f"{k} {100 * vc.get(k, 0):4.1f} %" for k in ("FL", "SC", "FS", "LL", "TW", "--")) +
              f" | price and OI moved but flow disagreed {100 * x.unconfirmed.mean():.1f} %")


print("\n== share of minutes in each regime ==")
share("discovery", m.disc)
if HOLD:
    share("held-back", ~m.disc)


def stat(x, c):
    pdm = x.groupby("day")[c].mean()
    mu, lo, hi, n = lib.boot_days(pdm.values)
    p, k, nn = lib.sign_test(pdm)
    return f"{x[c].mean():+6.1f} [{lo:+6.1f},{hi:+6.1f}] d+{k}/{nn}"


def outcomes(lab, e, b):
    for ed, sel, selb in (("normal", ~e.expiry_day, ~b.expiry_day), ("expiry", e.expiry_day, b.expiry_day)):
        x, y = e[sel & (e.onset <= 345)], b[selb & (b.onset <= 345)]
        if x.empty:
            continue
        print(f"   -- {lab} {ed}: onsets, median duration (min), then s x move after the onset: event mean [90 % day-bootstrap of day means] days-positive --")
        for r in ("FL", "SC", "FS", "LL", "UP", "DN"):
            z = (y if r in ("UP", "DN") else x)
            z = z[z.regime == r]
            if len(z) < 3:
                print(f"      {r}: {len(z)} onsets")
                continue
            print(f"      {r}: n {len(z):3d} on {z.day.nunique():2d} days, dur {z.dur.median():3.0f} | in-episode {stat(z, 'in_move')} | c15 {stat(z, 'c15')} | c30 {stat(z, 'c30')} | c60 {stat(z, 'c60')} | win30 {100 * (z.c30 > 0).mean():.0f} %")
        z = x[x.regime == "TW"]
        if len(z) >= 3:
            allm = m[(m.disc if lab == "discovery" else ~m.disc) & (m.expiry_day if ed == "expiry" else ~m.expiry_day) & (m.minute >= W) & (m.minute <= 345)]
            print(f"      TW: n {len(z):3d} on {z.day.nunique():2d} days, dur {z.dur.median():3.0f} | |move_30| {z.abs30.mean():.1f} range_30 {z.range_30.mean():.1f} eff_30 {z.eff_30.mean():.2f} "
                  f"| all minutes: |move_30| {allm.move_30.abs().mean():.1f} range_30 {allm.range_30.mean():.1f} eff_30 {allm.eff_30.mean():.2f}")
        # the contrast that matters: does OI building against OI shedding change what follows a price move?
        for h in ("c15", "c30", "c60"):
            build_ = x[x.regime.isin(["FL", "FS"])].groupby("day")[h].mean()
            shed = x[x.regime.isin(["SC", "LL"])].groupby("day")[h].mean()
            d = (build_ - shed).dropna()
            p, k, n = lib.sign_test(d)
            print(f"      {h}: OI-building (FL, FS) {x[x.regime.isin(['FL', 'FS'])][h].mean():+.1f} (n {int(x.regime.isin(['FL', 'FS']).sum())}) against OI-shedding (SC, LL) {x[x.regime.isin(['SC', 'LL'])][h].mean():+.1f} "
                  f"(n {int(x.regime.isin(['SC', 'LL']).sum())}); same-day difference {lib.fmt(lib.boot_days(d.values))} days + {k}/{n} p={p:.2f}")


print("\n== what the forward did after each regime's onset (points) ==")
outcomes("discovery", E[E.disc], B[B.disc])
if HOLD:
    outcomes("held-back", E[~E.disc], B[~B.disc])


# ── OI placebo: the OI change series of another day at the same minute ──
def placebo(sel_days, nrep=50):
    days = sorted(m.day[sel_days].unique())
    piv = m.pivot(index="minute", columns="day", values="dOI_30")
    rng = np.random.default_rng(17)
    base = m[sel_days & ~m.expiry_day].copy()
    out = {h: [] for h in ("c15", "c30", "c60")}
    for _ in range(nrep):
        perm = {d: days[(i + 1 + rng.integers(0, len(days) - 1)) % len(days)] for i, d in enumerate(days)}
        fake = np.concatenate([piv[perm[d]].reindex(q.minute).values for d, q in base.groupby("day", sort=True)])
        b2 = base.sort_values(["day", "minute"]).copy()
        b2["regime"] = label(b2.dP_30, pd.Series(fake, index=b2.index), b2.nf_30, b2.gap_30)
        rows = []
        for d, q in b2.groupby("day"):
            qi = q.set_index("minute")
            for l, a, b_ in episodes(q, "regime"):
                if l == "TW" or a > 345:
                    continue
                rows.append((l in ("FL", "FS"), *[DIR[l] * qi.at[a, f"move_{h}"] for h in (15, 30, 60)]))
        r = pd.DataFrame(rows, columns=["build", "c15", "c30", "c60"])
        for h in out:
            out[h].append(r[r.build][h].mean() - r[~r.build][h].mean())
    return {h: (float(np.mean(v)), float(np.std(v))) for h, v in out.items()}


print("\n== OI placebo (normal days): building minus shedding when dOI comes from another day, 50 draws ==")
for lab, sel, e in (("discovery", m.disc, E[E.disc]), ("held-back", ~m.disc, E[~E.disc])):
    if lab == "held-back" and not HOLD:
        continue
    x = e[~e.expiry_day & (e.onset <= 345)]
    pl = placebo(sel)
    for h in ("c15", "c30", "c60"):
        real = x[x.regime.isin(["FL", "FS"])][h].mean() - x[x.regime.isin(["SC", "LL"])][h].mean()
        print(f"   {lab:9s} {h}: real {real:+.1f} | placebo mean {pl[h][0]:+.1f} sd {pl[h][1]:.1f}")

print("\n== every day: time in each regime (minutes) and the longest episodes ==")
show = E if HOLD else E[E.disc]
for d, q in show.groupby("day"):
    mm = m[m.day == d]
    vc = mm.regime.value_counts()
    big = q[q.regime != "TW"].sort_values("dur", ascending=False).head(3).sort_values("onset")
    tag = ("E" if q.expiry_day.iloc[0] else " ") + ("R" if q.roll_week.iloc[0] else " ")
    print(f"   {d} {tag} F {mm.F.iloc[1]:.0f}->{mm.F.iloc[-2]:.0f} | " + " ".join(f"{k}{int(vc.get(k, 0)):4d}" for k in ("FL", "SC", "FS", "LL", "TW")) + " | " +
          "; ".join(f"{r.regime} {r.time} {r.dur}m dOI {r.dOI_30 / 1e3:+.0f}k ({r.notional_cr:+,.0f} cr) in {r.in_move:+.0f} c30 {r.c30:+.0f}" for r in big.itertuples()))
