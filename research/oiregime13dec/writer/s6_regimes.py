"""13 Dec, writer angle, section 6: causal REGIMES in the writers' language, and what the index did in and after them.

    py -3.13 research/oiregime13dec/writer/s6_regimes.py disc|held     -> labels.parquet (always, all 37 days), out_s6_<which>.txt,
                                                                         onsets.csv (all days; every confirmed onset)
Inputs at minute m (all known at m), NEAR = strikes within 400 points of the forward:
  g_c, g_p   = net change of NEAR call / put open interest over the last 30 minutes / NEAR OI now      [share of the book]
  S_c, S_p   = stress = -(mark-to-market P&L) / premium collected, NEAR call / put book                [loss per rupee collected]
Thresholds (set from the discovery DISTRIBUTIONS of g and S, no outcome looked at; one set, never changed):
  THETA = 0.03 (3 % of the book in 30 minutes: writing if g > +THETA, covering if g < -THETA),  TAU = 0.25 (trapped if S >= TAU)
Raw label, first rule that fires:
  1 SQUEEZE    S_c >= TAU and g_c < -THETA      call writers trapped and buying back            expected index: up
  2 SLIDE      S_p >= TAU and g_p < -THETA      put writers trapped and buying back             expected: down
  3 FIGHT_C    S_c >= TAU and g_c > +THETA      call writers under water yet adding (defence)   expected: down (their intent)
  4 FIGHT_P    S_p >= TAU and g_p > +THETA      put writers under water yet adding              expected: up
  5 BOXED      g_c > THETA and g_p > THETA      two-sided writing                               expected: small range
  6 PUT_CTRL   g_p > THETA, g_c <= THETA        puts written, calls not: put writers in control expected: up
  7 CALL_CTRL  g_c > THETA, g_p <= THETA        calls written, puts not                         expected: down
  8 ABANDONED  g_c < -THETA and g_p < -THETA    both books being closed                         expected: none
  9 QUIET      otherwise
Regime = the raw label once it has held 10 consecutive minutes (onset stamped at that 10th minute, so it is causal); it
stays until another raw label has held 10 consecutive minutes.  Before the first confirmation of a day: NONE.
"""
import sys
import numpy as np, pandas as pd
from common import *
which = sys.argv[1] if len(sys.argv) > 1 else "disc"
THETA, TAU, HOLD = 0.03, 0.25, 10
DIR = dict(SQUEEZE=1, SLIDE=-1, FIGHT_C=-1, FIGHT_P=1, BOXED=0, PUT_CTRL=1, CALL_CTRL=-1, ABANDONED=0, QUIET=0, NONE=0)
st = state()
st["g_c"] = st.flu30_c / st.oi_cn.where(st.oi_cn > 0)
st["g_p"] = st.flu30_p / st.oi_pn.where(st.oi_pn > 0)
Sc, Sp, gc, gp = st.stress_cn, st.stress_pn, st.g_c, st.g_p
raw = np.select([(Sc >= TAU) & (gc < -THETA), (Sp >= TAU) & (gp < -THETA), (Sc >= TAU) & (gc > THETA), (Sp >= TAU) & (gp > THETA),
                 (gc > THETA) & (gp > THETA), (gp > THETA) & (gc <= THETA), (gc > THETA) & (gp <= THETA), (gc < -THETA) & (gp < -THETA)],
                ["SQUEEZE", "SLIDE", "FIGHT_C", "FIGHT_P", "BOXED", "PUT_CTRL", "CALL_CTRL", "ABANDONED"], default="QUIET")
raw = np.where(gc.isna() | gp.isna() | Sc.isna() | st.gap30, "NA", raw)
st["raw"] = raw
reg, epi, since = [], [], []
for d, g in st.groupby("day", sort=False):
    r = g.raw.values; cur, run, last, e, on = "NONE", 0, None, 0, 0
    for i, v in enumerate(r):
        run = run + 1 if v == last else 1
        last = v
        if v != "NA" and v != cur and run >= HOLD:
            cur, e, on = v, e + 1, i
        reg.append(cur); epi.append(e); since.append(i - on if cur != "NONE" else -1)
st["regime"], st["episode"], st["since_onset"] = reg, epi, since
st["regime_dir"] = st.regime.map(DIR)
st["past30"] = st.groupby("day").F.diff(30)
cols = ["day", "minute", "F", "expiry_day", "after_gap", "disc", "sig_rem", "iv_atm", "hours_left", "g_c", "g_p", "flr30_c", "flr30_p", "stress_cn", "stress_pn",
        "uw_cn", "uw_pn", "prem_cn", "prem_pn", "wpnl_cn", "wpnl_pn", "uwshare_cn", "uwshare_pn", "brshare_cn", "brshare_pn", "be_cn", "be_pn",
        "wpi_n", "stress_diff_n", "maxpain", "mp_gap", "mp_gap_sig", "pain_slope", "pain_curv", "pain_excess", "centroid_c", "centroid_p",
        "wallK_c", "wallK_p", "raw", "regime", "regime_dir", "episode", "since_onset"]
st[cols].to_parquet(os.path.join(HERE, "labels.parquet"))
# every confirmed onset, with the episode's own course
on = st[(st.since_onset == 0)].copy()
rows = []
for (d, e), g in st[st.episode > 0].groupby(["day", "episode"]):
    g = g.sort_values("minute"); a = g.iloc[0]
    rows.append(dict(day=d, onset=f"{9 + (15 + a.minute) // 60:02d}:{(15 + a.minute) % 60:02d}", minute=a.minute, regime=a.regime, dir=a.regime_dir, expiry_day=a.expiry_day,
                     dur=len(g), F_on=a.F, F_end=g.F.iloc[-1], during=g.F.iloc[-1] - a.F, g_c=a.g_c, g_p=a.g_p, S_c=a.stress_cn, S_p=a.stress_pn,
                     fl_c_cr=a.flr30_c / 1e7, fl_p_cr=a.flr30_p / 1e7, uw_c_cr=a.uw_cn / 1e7, uw_p_cr=a.uw_pn / 1e7, past30=a.past30,
                     move_30=a.move_30, move_60=a.move_60, range_30=a.range_30, eff_30=a.eff_30, disc=a.disc))
ons = pd.DataFrame(rows)
ons.to_csv(os.path.join(HERE, "onsets.csv"), index=False)

x, o = split(st, which), split(ons, which)
out = open(os.path.join(HERE, f"out_s6_{which}.txt"), "w", encoding="utf-8")
def P(*a):
    print(*a); print(*a, file=out)
pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda v: f"{v:,.2f}")
nd = x.day.nunique()
P(f"#### {which}: {nd} days, {len(o)} confirmed onsets")
P("\n== A. census ==")
c = x[x.minute >= 40].groupby("regime").agg(minutes=("day", "size"), days=("day", "nunique"))
c["share%"] = 100 * c.minutes / c.minutes.sum()
e = o.groupby("regime").agg(episodes=("day", "size"), med_dur=("dur", "median"), mean_dur=("dur", "mean"))
P(c.join(e).sort_values("minutes", ascending=False).to_string())
for lab, sel in (("normal", ~x.expiry_day), ("expiry", x.expiry_day)):
    P(f"  share of minutes, {lab} days: " + ", ".join(f"{k} {v:.0f}%" for k, v in (100 * x[sel & (x.minute >= 40)].regime.value_counts(normalize=True)).items()))

P("\n== B. persistence: P(same regime 45 minutes later | regime now) against the regime's base rate (sampled every 15 minutes) ==")
s = x[(x.minute >= 45) & (x.minute <= 315) & (x.minute % 15 == 0)].copy()
nxt = x.set_index(["day", "minute"]).regime
s["reg45"] = [nxt.get((d, m + 45), None) for d, m in zip(s.day, s.minute)]
base = s.reg45.value_counts(normalize=True)
for r, g in s.groupby("regime"):
    if r == "NONE": continue
    P(f"  {r:10s} rows {len(g):4d} days {g.day.nunique():2d}  P(same at +45) {100 * (g.reg45 == r).mean():5.1f}%   base rate {100 * base.get(r, 0):5.1f}%")

P("\n== C. DURING: what the index did inside each episode (onset to end), points; signed by the expected direction where there is one ==")
for r, g in o.groupby("regime"):
    dr = DIR[r]
    v = (g.during * (dr if dr else 1)).groupby(g.day).mean()
    P(f"  {r:10s} ep {len(g):3d}  {'signed' if dr else 'raw   '} " + fmt(day_stat(v), " pts") + f"   |during| median {g.during.abs().median():5.1f}")

P("\n== D. AFTER ONSET: move_h signed by the expected direction; and the price-only placebo (sign of the past 30-minute move) at the same minutes ==")
for r, g in o.groupby("regime"):
    dr = DIR[r]
    for h in (30, 60):
        if dr:
            P(f"  {r:10s} h={h} ep {g[f'move_{h}'].notna().sum():3d}  regime  " + fmt(day_stat((dr * g[f"move_{h}"]).groupby(g.day).mean()), " pts"))
        P(f"  {r:10s} h={h} {'':7s} momentum" + fmt(day_stat((np.sign(g.past30) * g[f"move_{h}"]).groupby(g.day).mean()), " pts"))
        P(f"  {r:10s} h={h} {'':7s} raw move" + fmt(day_stat(g[f"move_{h}"].groupby(g.day).mean()), " pts"))
dd = o[o["dir"] != 0]
for lab, e2 in (("all directional regimes", dd), ("  normal days", dd[~dd.expiry_day]), ("  expiry days", dd[dd.expiry_day]), ("  control only (PUT_CTRL, CALL_CTRL)", dd[dd.regime.isin(["PUT_CTRL", "CALL_CTRL"])]),
                ("  trapped only (SQUEEZE, SLIDE)", dd[dd.regime.isin(["SQUEEZE", "SLIDE"])]), ("  fight only (FIGHT_C, FIGHT_P)", dd[dd.regime.isin(["FIGHT_C", "FIGHT_P"])])):
    for h in (30, 60):
        P(f"  {lab:38s} h={h} ep {len(e2):3d} regime   " + fmt(day_stat((e2["dir"] * e2[f"move_{h}"]).groupby(e2.day).mean()), " pts"))
        P(f"  {'':38s} h={h}        momentum " + fmt(day_stat((np.sign(e2.past30) * e2[f"move_{h}"]).groupby(e2.day).mean()), " pts"))

P("\n== E. EVERY sampled minute in a regime (15-minute grid): signed move, and range_30 / eff_30 against the same day's other minutes ==")
dayavg = s.groupby("day")[["range_30", "eff_30"]].transform("mean")
s["range_x"] = s.range_30 - dayavg.range_30; s["eff_x"] = s.eff_30 - dayavg.eff_30
alld = sorted(x.day.unique()); pv = x.pivot(index="minute", columns="day", values="regime")
mp = {d: alld[(i + 3) % len(alld)] for i, d in enumerate(alld)}
s["regime_plc"] = [pv.at[m, mp[d]] for d, m in zip(s.day, s.minute)]
for r in ("SQUEEZE", "SLIDE", "FIGHT_C", "FIGHT_P", "BOXED", "PUT_CTRL", "CALL_CTRL", "ABANDONED", "QUIET"):
    g = s[s.regime == r]; gp_ = s[s.regime_plc == r]
    if not len(g): P(f"  {r:10s} none"); continue
    dr = DIR[r]
    if dr:
        for h in (30, 60):
            P(f"  {r:10s} rows {len(g):4d} signed move_{h}: " + fmt(day_stat((dr * g[f"move_{h}"]).groupby(g.day).mean()), " pts")
              + f"  || other-day label: {day_stat((dr * gp_[f'move_{h}']).groupby(gp_.day).mean())['mean']:+.1f}")
    P(f"  {r:10s} rows {len(g):4d} range_30 - day avg: " + fmt(day_stat(g.range_x.groupby(g.day).mean()), " pts") + f"  || other-day label: {day_stat(gp_.range_x.groupby(gp_.day).mean())['mean']:+.1f}")
    P(f"  {r:10s} rows {len(g):4d} eff_30 - day avg  : " + fmt(day_stat(g.eff_x.groupby(g.day).mean()), "") + f"  || other-day label: {day_stat(gp_.eff_x.groupby(gp_.day).mean())['mean']:+.2f}")
out.close()
