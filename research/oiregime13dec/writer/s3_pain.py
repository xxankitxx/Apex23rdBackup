"""13 Dec, writer angle, section 3: settlement pain. Does the forward drift toward max pain?

    py -3.13 research/oiregime13dec/writer/s3_pain.py disc|held      -> out_s3_<which>.txt
Frozen before looking (one specification, no variants):
  gap(m)   = maxpain(m) - F(m)                      points the forward must travel to reach max pain
  pull_h   = sign(gap) * move_h                     points travelled TOWARD max pain in the next h minutes
  beta_h   = OLS slope of move_h on gap (no intercept)   share of the gap closed in h minutes
  sampled at minutes 15..315 step 15, gap minutes dropped.
Placebos: P1 gap from ANOTHER day at the same minute (cyclic shifts 2,3,5,7 days), P2 price only: the 09:30 forward
  (reversion to the morning level), P3 price only: the 100-point round number nearest the 09:30 forward.
Bucketed by time left: normal days (>= 1 day left), expiry morning (> 3 h left), expiry afternoon (<= 3 h left).
Stake test: is pull larger when the rupees at stake, |pain_slope| x sig_rem, are above the discovery median of the bucket?
Pin test: per-day Spearman of range_30 with pain curvature at the forward (and, price only, with closeness to a round 100).
"""
import sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from common import *
which = sys.argv[1] if len(sys.argv) > 1 else "disc"
st = state()
out = open(os.path.join(HERE, f"out_s3_{which}.txt"), "w", encoding="utf-8")
def P(*a):
    print(*a); print(*a, file=out)
pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda v: f"{v:,.2f}")
st["gap"] = st.maxpain - st.F
a930 = st[st.minute == 15].set_index("day").F
st["anchor_open"] = st.day.map(a930)
st["anchor_round"] = (st.anchor_open / 100).round() * 100
st["bucket"] = np.where(~st.expiry_day, "normal", np.where(st.hours_left > 3, "exp_am", "exp_pm"))
st["stake"] = st.pain_slope.abs() * st.sig_rem                          # rupees the writers stand to lose/gain on a 1-sd move
disc = split(st, "disc")
stake_med = disc[(disc.minute % 15 == 0) & (disc.minute >= 15)].groupby("bucket").stake.median()
x = split(st, which)
s = x[(x.minute >= 15) & (x.minute <= 315) & (x.minute % 15 == 0) & ~x.after_gap].copy()
alld = sorted(x.day.unique())
gp = x.pivot(index="minute", columns="day", values="gap")
P(f"#### {which}: {len(alld)} days; stake medians from discovery (crore): {(stake_med / 1e7).round(1).to_dict()}")

P("\n== A. Where the forward sits against max pain (sampled minutes) ==")
g = s.groupby("bucket").agg(n_days=("day", "nunique"), rows=("day", "size"), abs_gap_pts=("gap", lambda v: v.abs().median()),
                            abs_gap_sig=("mp_gap_sig", lambda v: v.abs().median()), F_above=("gap", lambda v: (v < 0).mean()),
                            slope_lakh_pt=("pain_slope", lambda v: v.abs().median() / 1e5), curv=("pain_curv", "median"),
                            excess_cr=("pain_excess", lambda v: v.median() / 1e7), pain_now_cr=("pain_now", lambda v: v.median() / 1e7))
P(g.to_string())

def tests(s, tag):
    tg = dict(MAXPAIN=s.gap.values, P2_open=(s.anchor_open - s.F).values, P3_round=(s.anchor_round - s.F).values)
    for k in (2, 3, 5, 7):
        mp = {d: alld[(i + k) % len(alld)] for i, d in enumerate(alld)}
        tg[f"P1_shift{k}"] = np.array([gp.at[m, mp[d]] for d, m in zip(s.day, s.minute)])
    for nm, gv in tg.items():
        for h in (30, 60):
            mv = s[f"move_{h}"].values
            ok = np.isfinite(mv) & np.isfinite(gv)
            y = pd.Series(np.sign(gv[ok]) * mv[ok], index=s.day.values[ok]).groupby(level=0).mean()
            # beta with day bootstrap
            df = pd.DataFrame(dict(d=s.day.values[ok], g=gv[ok], m=mv[ok]))
            sxy = (df.g * df.m).groupby(df.d).sum(); sxx = (df.g ** 2).groupby(df.d).sum()
            rng = np.random.default_rng(5); idx = rng.integers(0, len(sxy), (2000, len(sxy)))
            bs = sxy.values[idx].sum(1) / sxx.values[idx].sum(1)
            P(f"  {tag:10s} {nm:10s} h={h:2d}  pull " + fmt(day_stat(y), " pts") + f"   beta {sxy.sum() / sxx.sum():+.3f} [{np.quantile(bs, .05):+.3f}, {np.quantile(bs, .95):+.3f}]")

P("\n== B. Pull toward max pain against the placebos ==")
for b in ("normal", "exp_am", "exp_pm"):
    e = s[s.bucket == b]
    if len(e):
        tests(e, b)

P("\n== C. By size of the gap in units of the expected remaining move (|gap|/sig_rem), MAXPAIN only, h=30 and 60 ==")
s["gb"] = pd.cut(s.mp_gap_sig.abs(), [0, 0.25, 0.5, 1.0, 99], labels=["<0.25", "0.25-0.5", "0.5-1", ">1"])
for b in ("normal", "exp_am", "exp_pm"):
    for gb, e in s[s.bucket == b].groupby("gb", observed=True):
        for h in (30, 60):
            y = (np.sign(e.gap) * e[f"move_{h}"]).groupby(e.day).mean()
            P(f"  {b:7s} |gap|/sig {gb:9s} h={h}: rows {len(e):3d}  " + fmt(day_stat(y), " pts"))

P("\n== D. Stake: pull_30/60 when |pain_slope| x sig_rem is above / below the discovery median of the bucket ==")
for b in ("normal", "exp_am", "exp_pm"):
    e = s[s.bucket == b]
    for lab, sel in (("high stake", e.stake > stake_med.get(b, np.nan)), ("low stake", e.stake <= stake_med.get(b, np.nan))):
        for h in (30, 60):
            y = (np.sign(e.gap[sel]) * e[f"move_{h}"][sel]).groupby(e.day[sel]).mean()
            P(f"  {b:7s} {lab:10s} h={h}: rows {int(sel.sum()):3d}  " + fmt(day_stat(y), " pts"))

P("\n== E. Did the day END nearer max pain than it stood?  |F_close - maxpain(m)| < |F(m) - maxpain(m)|, m = 09:30, 12:30, 14:00 ==")
close = x[x.minute == 374].set_index("day").F
for mnt in (15, 195, 285):
    r = x[x.minute == mnt].set_index("day")
    for nm, tgt in (("MAXPAIN", r.maxpain), ("P3_round", r.anchor_round)):
        nearer = (close - tgt).abs() < (r.F - tgt).abs()
        frac = ((close - r.F) * np.sign(tgt - r.F))                          # points moved toward the target by the close
        for lab, sel in (("normal", ~r.expiry_day), ("expiry", r.expiry_day)):
            P(f"  m={mnt:3d} {nm:9s} {lab:7s}: ended nearer on {int(nearer[sel].sum())}/{int(sel.sum())} days;  toward-target move " + fmt(day_stat(frac[sel]), " pts"))

P("\n== F. Pin: per-day Spearman of range_30 with (a) pain curvature at F, (b) closeness to a 100-point round number (price only) ==")
s["round_close"] = -np.abs(s.F - (s.F / 100).round() * 100)
for lab, e in (("normal", s[~s.expiry_day]), ("expiry", s[s.expiry_day])):
    for nm in ("pain_curv", "round_close"):
        rho = e.dropna(subset=["range_30"]).groupby("day").apply(lambda g: spearmanr(g[nm], g.range_30)[0] if len(g) > 6 else np.nan)
        P(f"  {lab:7s} {nm:11s}: " + fmt(day_stat(rho), " rho"))
out.close()
