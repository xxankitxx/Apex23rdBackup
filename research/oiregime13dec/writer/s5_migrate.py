"""13 Dec, writer angle, section 5: wall migration. Does the index follow the writers' centre of mass, lead it, or neither?

    py -3.13 research/oiregime13dec/writer/s5_migrate.py disc|held     -> out_s5_<which>.txt
Frozen before looking (one specification):
  series  c = centroid_c, p = centroid_p (OI-weighted mean strike of the whole chain, fixed strike set within a day),
          b = (c + p)/2 the book's centre, mp = maxpain.   All move only because OI moved (not because F moved).
  d5X(t) = X(t) - X(t-5) on a 5-minute grid (minutes 20..370), gap windows dropped.
  xcorr(L) = per-day correlation of d5X(t) with d5F(t + 5L), L = -6..+6.   L > 0: the book moved FIRST (book leads);
             L < 0: the index moved first (book follows).  Day mean, 90% day-bootstrap, sign test.
  placebo: X from another day (cyclic shift 3 days) against this day's F.
  regression: move_30 = a*past30F + b*past30X ; b by day bootstrap (does the book's shift add to price?).
  roll events: the wall strike (cwall_K / pwall_K) changes while BOTH old and new strike stay at least 30 points beyond F
               at m-1 and m (so the change is OI, not F crossing a strike). dir = sign(new - old).
               before = dir*(F(m) - F(m-30)), after_h = dir*move_h.
"""
import sys
import numpy as np, pandas as pd
from common import *
which = sys.argv[1] if len(sys.argv) > 1 else "disc"
st = state()
st["centroid_b"] = 0.5 * (st.centroid_c + st.centroid_p)
x = split(st, which).copy()
out = open(os.path.join(HERE, f"out_s5_{which}.txt"), "w", encoding="utf-8")
def P(*a):
    print(*a); print(*a, file=out)
alld = sorted(x.day.unique())
P(f"#### {which}: {len(alld)} days")
grid = np.arange(20, 371, 5)
piv = {c: x.pivot(index="minute", columns="day", values=c) for c in ("F", "centroid_c", "centroid_p", "centroid_b", "maxpain", "after_gap")}
def d5(c, day):
    v = piv[c][day].reindex(grid).values.astype(float)
    g = piv["after_gap"][day].astype(float).rolling(5, min_periods=1).max().reindex(grid).values > 0
    d = np.diff(v, prepend=np.nan); d[g] = np.nan
    return d
P("\n== A. how far the centres move in a day (points, |15:25 - 09:35|), median over days ==")
for c in ("centroid_c", "centroid_p", "maxpain", "F"):
    a = (piv[c].loc[370] - piv[c].loc[20]).abs()
    P(f"  {c:11s} median {a.median():7.1f}   max {a.max():7.1f}")
P("\n== B. lead-lag, 5-minute changes.  L>0 book leads, L<0 book follows the index ==")
exp = x.groupby("day").expiry_day.first()
for c in ("centroid_c", "centroid_p", "centroid_b", "maxpain"):
    for lab, ds in (("normal", [d for d in alld if not exp[d]]), ("expiry", [d for d in alld if exp[d]])):
        for plc in (0, 3):
            res = {}
            for L in range(-6, 7):
                r = {}
                for i, d in enumerate(ds):
                    src = ds[(i + plc) % len(ds)]
                    a, f = d5(c, src), d5("F", d)
                    if L > 0: a2, f2 = a[:-L], f[L:]
                    elif L < 0: a2, f2 = a[-L:], f[:L]
                    else: a2, f2 = a, f
                    ok = np.isfinite(a2) & np.isfinite(f2)
                    if ok.sum() > 20 and np.std(a2[ok]) > 0:
                        r[d] = np.corrcoef(a2[ok], f2[ok])[0, 1]
                res[L] = day_stat(pd.Series(r))
            tag = "PLACEBO(other day)" if plc else "real"
            P(f"  {c:11s} {lab:6s} {tag:18s} " + " ".join(f"L{L:+d}:{res[L]['mean']:+.2f}" for L in range(-6, 7)))
            if not plc:
                P(f"  {'':11s} {'':6s} days>0 of n       " + " ".join(f"L{L:+d}:{res[L]['pos']:>2}/{res[L]['n']:<2}" for L in range(-6, 7)))
P("\n== C. does the book's 30-minute shift add to price?  move_h = a*past30F + b*past30X  (b: index points per point of shift) ==")
s = x[(x.minute >= 45) & (x.minute <= 315) & (x.minute % 15 == 0) & ~x.gap30].copy()
for c in ("centroid_c", "centroid_p", "centroid_b", "maxpain"):
    x["p30_" + c] = x.groupby("day")[c].diff(30)
x["p30_F"] = x.groupby("day").F.diff(30)
s = x.loc[s.index]
for lab, e in (("normal", s[~s.expiry_day]), ("expiry", s[s.expiry_day])):
    for c in ("centroid_c", "centroid_p", "centroid_b", "maxpain"):
        for h in (30, 60):
            r = e.dropna(subset=[f"move_{h}", "p30_F", "p30_" + c])
            def co(g):
                A = np.column_stack([np.ones(len(g)), g.p30_F, g["p30_" + c]])
                return np.linalg.lstsq(A, g[f"move_{h}"].values, rcond=None)[0][2]
            by = {d: g for d, g in r.groupby("day")}; dd = list(by); rng = np.random.default_rng(2)
            bs = [co(pd.concat([by[d] for d in rng.choice(dd, len(dd))])) for _ in range(500)]
            P(f"  {lab:6s} {c:11s} h={h}: b = {co(r):+6.2f}  90% [{np.quantile(bs, .05):+6.2f}, {np.quantile(bs, .95):+6.2f}]  sd of shift {r['p30_' + c].std():5.1f} pts  n days {len(dd)} rows {len(r)}")
P("\n== D. wall ROLL events (the largest strike changes by OI alone) ==")
rows = []
for d, g in x.groupby("day"):
    g = g.sort_values("minute").reset_index(drop=True)
    for nm, sgn in (("c", 1), ("p", -1)):
        K = g[f"wallK_{nm}"].values; F = g.F.values
        for m in range(31, len(g) - 1):
            if np.isfinite(K[m]) and np.isfinite(K[m - 1]) and K[m] != K[m - 1] and not g.after_gap[m]:
                if min(sgn * (K[m] - F[m]), sgn * (K[m - 1] - F[m]), sgn * (K[m] - F[m - 1]), sgn * (K[m - 1] - F[m - 1])) >= 30:
                    dr = np.sign(K[m] - K[m - 1])
                    rows.append(dict(day=d, side=nm, m=m, old=K[m - 1], new=K[m], dir=dr, expiry_day=g.expiry_day[m], before=dr * (F[m] - F[m - 30]),
                                     **{f"after_{h}": dr * g[f"move_{h}"][m] for h in (5, 15, 30, 60)}))
ev = pd.DataFrame(rows)
if len(ev):
    ev.to_csv(os.path.join(HERE, f"rolls_{which}.csv"), index=False)
    for lab, e in (("all", ev), ("call wall", ev[ev.side == "c"]), ("put wall", ev[ev.side == "p"]), ("normal days", ev[~ev.expiry_day]), ("expiry days", ev[ev.expiry_day])):
        P(f"  {lab:11s} events {len(e):3d} on {e.day.nunique():2d} days (flip-backs included)")
        for c in ("before", "after_5", "after_15", "after_30", "after_60"):
            P(f"     {c:9s} " + fmt(day_stat(e.groupby('day')[c].mean()), " pts"))
out.close()
