"""13 Dec, futures desk, step 3: basis, fair carry, the option-implied forward, and who leads. Writes state_basis.parquet,
out_leadlag.csv; prints. Add --holdout to print the held-back column (definitions are frozen on discovery days).

Definitions (points unless said):
  basis      = fut - spot                          (monthly future, mid of bid and ask, against the cash index)
  fair       = r x spot x tau_f                    r = one flat annual rate, least squares through the origin on the
                                                   discovery days' day-median basis (dividends are inside r, not split out)
  mis        = basis - fair                        rich (+) / cheap (-) against carry: a slow, day-level quantity
  bdev       = basis - median(basis over the 30 minutes before)     the fast part: rich/cheap against its own half hour
  syn        = F - spot                            the weekly put-call-parity forward against cash
  syn_mis    = syn - r x spot x T_years
  calend     = (fut - F) - r x spot x (tau_f - T_years)         future against the option forward, carry removed
Lead-lag (per second, own day): X leads Y by L when corr(dX[t], dY[t+L]) > 0. lead(X over Y) = sum_{L=1..10} c(L) - c(-L).
Error-correction shares: d x_t = a_x (x - y - c)_{t-1} + 10 lags of both changes + e. Component share of X
(Gonzalo-Granger) = a_y / (a_y - a_x); Hasbrouck information share bounds from the same a and the residual covariance.
    py -3.13 research/oiregime13dec/futures/s3_basis.py [--holdout]
"""
import os, sys
import numpy as np
import pandas as pd
import lib

HOLD = "--holdout" in sys.argv
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(lib.HERE))))
m = lib.load()
m["basis_l"] = m.fut - m.spot                      # fut = mid of the quoted bid and ask (no bid-ask bounce)
core = (m.minute >= 5) & (m.minute <= lib.SPOT_LAST) & ~m.after_gap

# ── carry ──
dm = m[core].groupby("day").agg(b=("basis_l", "median"), s=("spot", "median"), tau=("tau_f", "median"), disc=("disc", "first"),
                               fexp=("fexp", "first"), bsd=("basis_l", "std"), syn=("fwd_minus_spot", "median"), T=("T_years", "median"),
                               ed=("expiry_day", "first"))
x = dm[dm.disc]
r = float((x.b * x.s * x.tau).sum() / ((x.s * x.tau) ** 2).sum())
print(f"flat carry rate fitted on {len(x)} discovery days: r = {100 * r:.2f} % a year (through the origin)")
dm["fair"] = r * dm.s * dm.tau
dm["mis"] = dm.b - dm.fair
dm["impl_r"] = dm.b / (dm.s * dm.tau)
dm["syn_fair"] = r * dm.s * dm["T"]
dm["syn_mis"] = dm.syn - dm.syn_fair
dm["days_left"] = dm.tau * 365
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 99)
show = dm if HOLD else dm[dm.disc]
print(show[["fexp", "ed", "days_left", "b", "fair", "mis", "impl_r", "bsd", "syn", "syn_fair", "syn_mis"]].round(3).to_string())
for lab, q in (("discovery", dm[dm.disc]), ("held-back", dm[~dm.disc])):
    if lab == "held-back" and not HOLD:
        continue
    print(f"{lab}: days {len(q)}  mis median {q.mis.median():+.1f} mean {q.mis.mean():+.1f} sd {q.mis.std():.1f} | rich days {(q.mis > 0).sum()} | "
          f"intraday sd of basis median {q.bsd.median():.1f} | syn_mis median {q.syn_mis.median():+.1f} sd {q.syn_mis.std():.1f}")

m["fair"] = r * m.spot * m.tau_f
m["mis"] = m.basis_l - m.fair
m["bdev"] = m.basis_l - m.groupby("day").basis_l.transform(lambda s: s.shift(1).rolling(30, min_periods=15).median())
m["syn_mis"] = m.fwd_minus_spot - r * m.spot * m.T_years
m["calend"] = (m.fut - m.F) - r * m.spot * (m.tau_f - m.T_years)
m["cdev"] = m.calend - m.groupby("day").calend.transform(lambda s: s.shift(1).rolling(30, min_periods=15).median())
m["sdev"] = m.syn_mis - m.groupby("day").syn_mis.transform(lambda s: s.shift(1).rolling(30, min_periods=15).median())
g = m.groupby("day")
for h in (5, 15, 30):
    m[f"dspot_{h}"] = g.spot.shift(-h) - m.spot
    m[f"dfut_{h}"] = g.fut.shift(-h) - m.fut
    m[f"dbas_{h}"] = g.basis_l.shift(-h) - m.basis_l


# ── what follows a rich / cheap basis ──
for _c in ("bdev", "cdev", "sdev"):
    m[_c + "_lag"] = m.groupby("day")[_c].shift(1)             # the reading one minute old: no price print on both sides


def slopes(xc, yc, sel, shuffle=False, seed=3):
    """per-day OLS slope of y (change from minute m on) on x read at minute m-1; with shuffle the x series is taken
    from another day (same minutes): the placebo"""
    out = {}
    days = sorted(m.day[sel].unique())
    rng = np.random.default_rng(seed)
    perm = {d: days[(i + 1 + rng.integers(0, len(days) - 1)) % len(days)] for i, d in enumerate(days)}
    piv = m.pivot(index="minute", columns="day", values=xc + "_lag") if shuffle else None
    for d in days:
        q = m[sel & (m.day == d)]
        xv = piv[perm[d]].reindex(q.minute).values if shuffle else q[xc + "_lag"].values
        ok = np.isfinite(xv) & np.isfinite(q[yc].values)
        if ok.sum() < 60 or np.nanstd(xv[ok]) == 0:
            continue
        xx = xv[ok] - xv[ok].mean()
        out[d] = float((xx * q[yc].values[ok]).sum() / (xx ** 2).sum())
    return pd.Series(out)


def table(xc, title):
    print(f"\n== {title}: per-day slope (points of outcome per point of {xc}), mean [90 % day-bootstrap], days +/n, sign-test p ==")
    for lab, dsel in (("discovery", m.disc), ("held-back", ~m.disc)):
        if lab == "held-back" and not HOLD:
            continue
        for ed, esel in (("normal", ~m.expiry_day), ("expiry", m.expiry_day)):
            for yc in ("dspot_5", "dfut_5", "dbas_5", "dspot_15", "dfut_15", "dbas_15", "dspot_30", "dfut_30", "move_30"):
                s = slopes(xc, yc, core & dsel & esel)
                p, k, n = lib.sign_test(s)
                sp = np.array([slopes(xc, yc, core & dsel & esel, shuffle=True, seed=sd).mean() for sd in range(20)])
                print(f"   {lab:9s} {ed:6s} {yc:8s}: {lib.fmt(lib.boot_days(s.values))}  +{k}/{n} p={p:.3f} | day-shuffle placebo, 20 draws: mean {sp.mean():+.2f} sd {sp.std():.2f}")


m["pdev"] = m.fut - m.groupby("day").fut.transform(lambda s: s.shift(1).rolling(30, min_periods=15).median())
m["pdev_lag"] = m.groupby("day").pdev.shift(1)


def partial(xc, yc, sel):
    """per-day two-regressor OLS: y on x[m-1] and on the future's own stretch pdev[m-1] (price-only baseline).
    Returns the two slopes per day."""
    out = {}
    for d, q in m[sel].groupby("day"):
        A = np.column_stack([q[xc + "_lag"].values, q.pdev_lag.values, np.ones(len(q))])
        y = q[yc].values
        ok = np.isfinite(A).all(1) & np.isfinite(y)
        if ok.sum() < 60:
            continue
        b, *_ = np.linalg.lstsq(A[ok], y[ok], rcond=None)
        out[d] = (b[0], b[1])
    return pd.DataFrame(out, index=["x", "pdev"]).T


table("bdev", "fast basis deviation (future against cash)")
print("\n== price-only baseline: is it the basis, or just a stretched price? slopes of move_30 on the reading, alone and beside pdev ==")
print("   pdev = future minus its own 30-minute median (no cash index in it)")
for lab, dsel in (("discovery", m.disc), ("held-back", ~m.disc)):
    if lab == "held-back" and not HOLD:
        continue
    sel = core & dsel & ~m.expiry_day
    s0 = slopes("pdev", "move_30", sel)
    p, k, n = lib.sign_test(s0)
    print(f"   {lab:9s} normal pdev alone: {lib.fmt(lib.boot_days(s0.values))} +{k}/{n} p={p:.3f}")
    for xc in ("bdev", "cdev", "sdev"):
        pt = partial(xc, "move_30", sel)
        p, k, n = lib.sign_test(pt.x)
        print(f"   {lab:9s} normal {xc} beside pdev: {lib.fmt(lib.boot_days(pt.x.values))} +{k}/{n} p={p:.3f} | pdev beside it {pt.pdev.mean():+.2f}")
table("cdev", "future against the option forward (carry removed), fast deviation")
table("sdev", "option forward against cash (carry removed), fast deviation")

# slow mis: day level. does a rich open say anything about the day?
m["mis_open"] = m.day.map(m[(m.minute >= 5) & (m.minute <= 15)].groupby("day").mis.median())
dd = m[m.minute == 15].set_index("day")
day_move = m[m.minute == 360].set_index("day").spot - dd.spot
dm["mis_open"] = dd.mis_open
dm["rest_move"] = day_move
# causal richness: against the median of the previous sessions' mis in the same contract
dm["mis_rel"] = np.nan
for fe, q in dm.groupby("fexp"):
    dm.loc[q.index, "mis_rel"] = q.mis_open - q.mis.shift(1).expanding().median()
print("\n== slow richness at 09:20-09:30 (against carry, and against the contract's own earlier days) and the rest of the day (spot, 09:30 to 15:15) ==")
for lab, q in (("discovery", dm[dm.disc]), ("held-back", dm[~dm.disc])):
    if lab == "held-back" and not HOLD:
        continue
    for c in ("mis_open", "mis_rel"):
        qq = q.dropna(subset=[c, "rest_move"])
        s = np.sign(qq[c]) * qq.rest_move
        p, k, n = lib.sign_test(s)
        print(f"   {lab:9s} sign({c}) x rest-of-day move: mean {s.mean():+.1f} pts, right {k}/{n} p={p:.2f}; corr {np.corrcoef(qq[c], qq.rest_move)[0, 1]:+.2f}; rich days {(qq[c] > 0).sum()}")

m[["day", "minute", "basis_l", "fair", "mis", "bdev", "syn_mis", "sdev", "calend", "cdev"]].to_parquet(os.path.join(lib.HERE, "state_basis.parquet"))


# ── who leads, per second ──
def ec_share(x, y, lags=10):
    """x, y: log-price-like levels per second (no NaN). Returns a_x, a_y, GG share of x, Hasbrouck share of x (low, high)."""
    z = (x - y) - np.mean(x - y)
    dx, dy = np.diff(x), np.diff(y)
    n = len(dx)
    rows = np.arange(lags, n)
    X = [z[rows]] + [dx[rows - k] for k in range(1, lags + 1)] + [dy[rows - k] for k in range(1, lags + 1)] + [np.ones(len(rows))]
    X = np.column_stack(X)
    bx, *_ = np.linalg.lstsq(X, dx[rows], rcond=None)
    by, *_ = np.linalg.lstsq(X, dy[rows], rcond=None)
    ex, ey = dx[rows] - X @ bx, dy[rows] - X @ by
    ax, ay = bx[0], by[0]
    om = np.cov(np.vstack([ex, ey]))
    psi = np.array([ay, -ax])                                  # alpha-perp: weights of the common factor
    gg = ay / (ay - ax) if ay != ax else np.nan
    tot = psi @ om @ psi
    sh = []
    for order in ((0, 1), (1, 0)):
        o = om[np.ix_(order, order)]
        c = np.linalg.cholesky(o)
        w = psi[list(order)] @ c
        s = w ** 2 / tot
        sh.append(s[order.index(0)])
    return ax, ay, gg, min(sh), max(sh)


def xcorr_lead(dx, dy, L=10):
    dx = (dx - dx.mean()) / dx.std()
    dy = (dy - dy.mean()) / dy.std()
    n = len(dx)
    c = {}
    for l in range(-L, L + 1):
        if l >= 0:
            c[l] = float((dx[:n - l] * dy[l:]).mean())
        else:
            c[l] = float((dx[-l:] * dy[:n + l]).mean())
    return c


from apex import fastlab as FL                                  # noqa: E402  read-only: per-second forward and futures mid
STEPS = (1, 5, 15, 60)
rows = []
for day in sorted(m.day.unique()):
    a = lib.aux(day)
    D = FL.load_day(day)
    fut = lib.ffill(np.asarray(D["fmid"], float))
    spot = lib.ffill(a["spot"])
    fw = lib.ffill(np.asarray(D["fwd"], float))
    black = np.asarray(D["black"], bool)
    ok = np.isfinite(fut) & np.isfinite(spot) & np.isfinite(fw) & np.isfinite(lib.ffill(a["fut"][:, 0])) & ~black
    ok[:300] = False
    ok[lib.SPOT_LAST * 60:] = False
    idx = np.where(ok)[0]
    cont = np.diff(idx) == 1
    row = dict(day=day, disc=day <= lib.DISC_END, expiry_day=bool(D["dte0"]), n=len(idx),
               fut_stale=float(np.mean(np.diff(fut[idx])[cont] == 0)), spot_stale=float(np.mean(np.diff(spot[idx])[cont] == 0)),
               fwd_stale=float(np.mean(np.diff(fw[idx])[cont] == 0)))
    ltp = lib.ffill(a["fut"][:, 0])
    for nx, ny, X, Y in (("fut", "spot", fut, spot), ("fut", "fwd", fut, fw), ("fwd", "spot", fw, spot), ("ltp", "fwd", ltp, fw)):
        for step in STEPS:
            xs, ys = np.log(X[idx][::step]), np.log(Y[idx][::step])
            good = (np.diff(idx[::step]) == step)
            dx, dy = np.diff(xs)[good], np.diff(ys)[good]
            c = xcorr_lead(dx, dy, L=10 if step == 1 else 3)
            L_ = 10 if step == 1 else 3
            row[f"{nx}>{ny}_lead_{step}s"] = sum(c[l] - c[-l] for l in range(1, L_ + 1))
            row[f"{nx}>{ny}_cm1_{step}s"] = c[-1]
            row[f"{nx}>{ny}_c0_{step}s"] = c[0]
            row[f"{nx}>{ny}_cp1_{step}s"] = c[1]
            if step == 1:
                row[f"{nx}>{ny}_peak_lag_s"] = max(c, key=c.get)
            if step <= 5:
                ax, ay, gg, lo, hi = ec_share(xs, ys, lags=10 if step == 1 else 6)
                row[f"{nx}>{ny}_gg_{step}s"] = gg
                row[f"{nx}>{ny}_islo_{step}s"] = lo
                row[f"{nx}>{ny}_ishi_{step}s"] = hi
    rows.append(row)
L = pd.DataFrame(rows)
L.to_csv(os.path.join(lib.HERE, "out_leadlag.csv"), index=False)
print("\n== who leads. X>Y: c(+1) = corr(dX[t], dY[t+1]) (X ahead), c(-1) = corr(dX[t], dY[t-1]) (Y ahead). median over days ==")
print(f"share of seconds with no change: future mid {L.fut_stale.median():.2f}, cash index {L.spot_stale.median():.2f}, option forward {L.fwd_stale.median():.2f}")
for lab, q in (("discovery", L[L.disc]), ("held-back", L[~L.disc])):
    if lab == "held-back" and not HOLD:
        continue
    for pair in ("fut>spot", "fut>fwd", "fwd>spot", "ltp>fwd"):
        for step in STEPS:
            ld = q[f"{pair}_lead_{step}s"]
            t = f"   {lab:9s} {pair:9s} {step:2d}s bars: c(-1) {q[f'{pair}_cm1_{step}s'].median():+.3f}  c(0) {q[f'{pair}_c0_{step}s'].median():+.3f}  c(+1) {q[f'{pair}_cp1_{step}s'].median():+.3f} | lead score {ld.median():+.3f}, first-named ahead on {(ld > 0).sum()}/{len(ld)} days"
            if step == 1:
                t += f" | peak lag {q[f'{pair}_peak_lag_s'].median():+.0f}s"
            if step <= 5:
                gg = q[f"{pair}_gg_{step}s"]
                t += f" | component share of first {gg.median():.2f} ({(gg > 0.5).sum()}/{len(gg)}), Hasbrouck {q[f'{pair}_islo_{step}s'].median():.2f}-{q[f'{pair}_ishi_{step}s'].median():.2f}"
            print(t)
