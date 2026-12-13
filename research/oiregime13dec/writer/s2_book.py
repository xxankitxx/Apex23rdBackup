"""13 Dec, writer angle, section 2: the writers' book. Stress, rupees under water, the writers' pressure index (WPI),
and whether WPI says anything about the next 30/60 minutes beyond price alone.

    py -3.13 research/oiregime13dec/writer/s2_book.py disc     (development)
    py -3.13 research/oiregime13dec/writer/s2_book.py held     (run ONCE after freezing)
Out: out_s2_<which>.txt
Signals (all frozen before any outcome was looked at, 3 signals x 2 horizons, nothing tuned):
  S1 sign(wpi_n)             WPI = sum(oi*|delta| over NEAR call strikes whose book is under water) - same for puts   [rupees a point]
  S2 sign(stress_diff_n)     (rupees under water calls - puts) / premium collected both sides, NEAR
  S3 sign(change of stress_diff_n over 30 minutes)
Baselines (price only): B1 sign(F - F_open), B2 sign(F - F 30 minutes ago).  Placebo: S1 taken from another day, same minute.
"""
import sys
import numpy as np, pandas as pd
from common import *
which = sys.argv[1] if len(sys.argv) > 1 else "disc"
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.float_format", lambda v: f"{v:,.2f}")
st = state()
out = open(os.path.join(HERE, f"out_s2_{which}.txt"), "w", encoding="utf-8")
def P(*a):
    print(*a); print(*a, file=out)
CR = 1e7
x = split(st, which).copy()
P(f"#### {which}: {x.day.nunique()} days")
P("\n== A. The book at 09:30 / 12:30 / 15:15 each day (NEAR strikes, crore rupees; stress = loss / premium collected) ==")
t = x[x.minute.isin([15, 195, 360])].copy()
for c in ("prem_cn", "prem_pn", "wpnl_cn", "wpnl_pn", "uw_cn", "uw_pn"):
    t[c] /= CR
t["wpi_lakh"] = t.wpi_n / 1e5
P(t[["day", "minute", "expiry_day", "F", "prem_cn", "prem_pn", "wpnl_cn", "wpnl_pn", "uw_cn", "uw_pn", "stress_cn", "stress_pn", "uwshare_cn", "uwshare_pn",
     "brshare_cn", "brshare_pn", "be_cn", "be_pn", "wpi_lakh"]].to_string(index=False))

P("\n== B. How much of stress is just the index's path?  per-day correlation of stress_diff_n with (F - F_open), minutes 15..370 ==")
c = x[x.minute >= 15].groupby("day").apply(lambda g: np.corrcoef(g.stress_diff_n, g.F - g.F_open)[0, 1])
P(f"median corr {c.median():.3f}  min {c.min():.3f}  days with corr > 0.9: {(c > 0.9).sum()}/{len(c)}")
c2 = x[x.minute >= 15].groupby("day").apply(lambda g: np.corrcoef(g.wpi_n, g.F - g.F_open)[0, 1])
P(f"WPI: median corr {c2.median():.3f}  min {c2.min():.3f}  days > 0.9: {(c2 > 0.9).sum()}/{len(c2)}")

P("\n== C. Does the side under water predict the next move?  per-day mean of signal x move_h (index points), minutes 30..315 step 15 ==")
x["past30"] = x.groupby("day").F.diff(30)
x["dstress30"] = x.groupby("day").stress_diff_n.diff(30)
s = x[(x.minute >= 30) & (x.minute <= 315) & (x.minute % 15 == 0) & ~x.gap30].copy()
sig = dict(S1_wpi=np.sign(s.wpi_n), S2_stress=np.sign(s.stress_diff_n), S3_dstress=np.sign(s.dstress30),
           B0_always_up=np.ones(len(s)), B1_from_open=np.sign(s.F - s.F_open), B2_past30=np.sign(s.past30))
sig["S3_when_not_B2"] = np.where(np.sign(s.dstress30) != np.sign(s.past30), np.sign(s.dstress30), 0.0)
P(f"S3 agrees in sign with B2 (the past 30-minute move) on {100 * (np.sign(s.dstress30) == np.sign(s.past30)).mean():.1f} % of {len(s)} sampled minutes")
# placebo: S1 from another day (cyclic shift by k days within this set), same minute
alld = sorted(split(st, which).day.unique())
wp = split(st, which).pivot(index="minute", columns="day", values="wpi_n")
for k in (1, 2, 3, 5, 7):
    mp = {d: alld[(i + k) % len(alld)] for i, d in enumerate(alld)}
    sig[f"P_wpi_shift{k}"] = np.sign(np.array([wp.at[m, mp[d]] for d, m in zip(s.day, s.minute)]))
for grp, sel in (("all days", np.ones(len(s), bool)), ("normal days", ~s.expiry_day.values), ("expiry days", s.expiry_day.values)):
    P(f"-- {grp}")
    for nm, v in sig.items():
        for h in (30, 60):
            y = pd.Series(np.asarray(v)[sel] * s[f"move_{h}"].values[sel], index=s.day.values[sel])
            P(f"  {nm:14s} h={h:2d}  " + fmt(day_stat(y.groupby(level=0).mean()), " pts"))

P("\n== D. Beyond price: move_h = a*past30 + b*(F-F_open) + c*stress_diff_n(z-scored) ; c in points per 1 sd, bootstrap over days ==")
r = s.dropna(subset=["move_30", "move_60", "past30", "stress_diff_n"]).copy()
r["zs"] = (r.stress_diff_n - r.stress_diff_n.mean()) / r.stress_diff_n.std()
r["zw"] = (r.wpi_n - r.wpi_n.mean()) / r.wpi_n.std()
def coef(g, h, col):
    A = np.column_stack([np.ones(len(g)), g.past30, g.F - g.F_open, g[col]])
    return np.linalg.lstsq(A, g[f"move_{h}"].values, rcond=None)[0][3]
dd = sorted(r.day.unique()); rng = np.random.default_rng(3)
by = {d: g for d, g in r.groupby("day")}
for col in ("zs", "zw"):
    for h in (30, 60):
        c0 = coef(r, h, col)
        bs = [coef(pd.concat([by[d] for d in rng.choice(dd, len(dd))]), h, col) for _ in range(600)]
        P(f"  {col} h={h}: c = {c0:+.2f} pts per sd   90% [{np.quantile(bs, .05):+.2f}, {np.quantile(bs, .95):+.2f}]   n days {len(dd)}, n rows {len(r)}")

P("\n== E. Extreme stress: minutes where one side's NEAR stress > +0.5 (loss over half the premium collected): what next? ==")
for nm, col, sg in (("call writers stressed", "stress_cn", +1), ("put writers stressed", "stress_pn", +1)):
    e = s[s[col] > 0.5]
    for h in (30, 60):
        y = e.groupby("day")[f"move_{h}"].mean()
        P(f"  {nm:24s} h={h}: rows {len(e):3d}  " + fmt(day_stat(y), " pts"))
out.close()
