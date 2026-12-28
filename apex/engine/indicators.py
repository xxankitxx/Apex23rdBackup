"""6 Dec (owner: "a panel where all different kinds of indicator breaches are displayed", "a count of how many
indicators point towards bullishness, bearishness or sideways").

Every indicator here reads ONE thing off one-minute data and says +1 (bullish), -1 (bearish) or 0 (sideways, or no
lean). The same code runs live (class Live, fed once a second by the engine) and on a recorded session
(research/indicators/, which fills the same arrays from a tape), so the counted record on the screen is the record of
exactly what the screen computes.

Rules of the file:
  * causal: the reading at bar b uses bars 0..b only (tests/test_indicators_6dec.py cuts the day short and compares);
  * a reading is a description of the market, NOT an entry rule and not a probability. What each one was worth on the
    recorded sessions is counted by the research tool and printed beside it;
  * an indicator that has no direction of its own (width, range, volume, entropy ...) says sideways when it reads
    quiet, and takes the direction of the recent move when it reads active. That convention is stated on the panel.

The minute table: the future's open, high, low, close, volume, signed volume (tick rule on the 1 Hz mid: an
approximation, there is no trade-by-trade tape), top-of-book sizes, the exchange's session VWAP; the spot, Bank Nifty,
the heavyweights' basket; and from the option chain a handful of sums around the money.
"""
import math

import numpy as np
import pandas as pd

from ..config import CONTINUOUS_MINUTES as NB
WARM_DAYS = 2                 # earlier sessions put in front of today's bars so the long averages are warm at 09:15
NEAR, WIDE = 175.0, 525.0     # option strikes "around the money", in points from the future

CATS = (("momentum", "Momentum"), ("volatility", "Volatility and expansion"), ("volume", "Volume"),
        ("trend", "Trend"), ("diverge", "Divergences"), ("levels", "Support and resistance"),
        ("flow", "Order flow"), ("options", "Options chain"), ("quant", "Quantitative"))

# What of the owner's list is NOT here, and why (printed on the panel and in the report; never dropped silently).
LEFT_OUT = (
    ("Footprint charts", "needs every trade with its price and aggressor; the feed gives one quote a second"),
    ("Microprice", "on a one-tick spread it is the order-book imbalance again (same sign, same turns); shown once"),
    ("Vanna exposure", "needs who holds each option; the gamma line already rests on that assumption once"),
    ("Charm exposure", "same reason as vanna"),
    ("Cross-strike IV divergence", "on this chain it is the skew reading again; shown once as skew"),
)

REG = []                      # (id, category, name, value format, function)


def ind(iid, cat, name, fmt="{:.2f}"):
    def deco(f):
        REG.append((iid, cat, name, fmt, f))
        return f
    return deco


# ------------------------------------------------------------------------------------------------- helpers
def S(x):
    return x if isinstance(x, pd.Series) else pd.Series(np.asarray(x, float))


def ema(x, n):
    return S(x).ewm(span=n, adjust=False, min_periods=1).mean()


def rma(x, n):
    return S(x).ewm(alpha=1.0 / n, adjust=False, min_periods=1).mean()


def sma(x, n):
    return S(x).rolling(n, min_periods=n).mean()


def wma(x, n):
    w = np.arange(1, n + 1, dtype=float)
    return S(x).rolling(n, min_periods=n).apply(lambda a: float(np.dot(a, w) / w.sum()), raw=True)


def hh(x, n):
    return S(x).rolling(n, min_periods=n).max()


def ll(x, n):
    return S(x).rolling(n, min_periods=n).min()


def sd(x, n):
    return S(x).rolling(n, min_periods=n).std(ddof=0)


def st(up, dn, ok=None):
    """+1 where up, -1 where dn, 0 elsewhere; NaN where `ok` is not finite (not ready)."""
    up, dn = np.asarray(up, bool), np.asarray(dn, bool)
    out = np.where(up, 1.0, np.where(dn, -1.0, 0.0))
    if ok is not None:
        out = np.where(np.isfinite(np.asarray(ok, float)), out, np.nan)
    return out


def slope(x, n):
    """least-squares slope per bar over the last n bars (NaN-safe by forward fill)."""
    a = S(x).ffill().to_numpy(float)
    t = np.arange(n, dtype=float) - (n - 1) / 2.0
    out = np.full(len(a), np.nan)
    if len(a) >= n:
        ok = np.isfinite(a)
        z = np.where(ok, a, 0.0)
        out[n - 1:] = np.convolve(z, t[::-1], mode="valid") / float((t * t).sum())
        bad = np.convolve((~ok).astype(float), np.ones(n), mode="valid") > 0
        out[n - 1:][bad] = np.nan
    return pd.Series(out)


def latch(up_in, dn_in, up_keep, dn_keep):
    """state that enters on a break and is kept while its keep-condition holds."""
    up_in, dn_in, up_keep, dn_keep = (np.asarray(a, bool) for a in (up_in, dn_in, up_keep, dn_keep))
    out = np.zeros(len(up_in))
    s = 0.0
    for i in range(len(out)):
        if up_in[i]:
            s = 1.0
        elif dn_in[i]:
            s = -1.0
        elif (s > 0 and not up_keep[i]) or (s < 0 and not dn_keep[i]):
            s = 0.0
        out[i] = s
    return out


def hold(ev, n):
    """an event (+1 / -1 at a bar) kept as a state for n bars; a newer event replaces it."""
    ev = np.nan_to_num(np.asarray(ev, float))
    out = np.zeros(len(ev))
    s, left = 0.0, 0
    for i in range(len(ev)):
        if ev[i] != 0:
            s, left = ev[i], n
        elif left > 0:
            left -= 1
            if left == 0:
                s = 0.0
        out[i] = s
    return out


def rsi_of(x, n):
    d = S(x).diff()
    u, dn = rma(d.clip(lower=0), n), rma((-d).clip(lower=0), n)
    return 100.0 - 100.0 / (1.0 + u / dn.replace(0.0, 1e-12))


class Table:
    """The minute table: every column a pandas Series of the same length; today starts at row d0."""

    def __init__(self, cols, d0, pri=None):
        self.n = len(cols["c"])
        self.d0 = int(d0)
        if not 0 <= self.d0 <= self.n:
            raise ValueError("Invalid start of current indicator session")
        for k, v in cols.items():
            if k != "oisg":
                expected = self.n - self.d0 if k == "oim" else self.n
                if v is not None and len(v) != expected:
                    raise ValueError(f"Indicator column {k} has {len(v)} rows, expected {expected}")
            if k != "oim":
                setattr(self, k, pd.Series(np.asarray(v, float)))
        self.oim = cols.get("oim")              # [today's bars, option columns] open interest, and its sides
        self.oisg = cols.get("oisg")
        self.pri = pri or {}                    # levels of earlier sessions: pdh, pdl, pdc, pwh, pwl, lo5_at ...
        self._m = {}
        self.o = self.o.fillna(self.c.shift(1))

    def m(self, key, fn):
        if key not in self._m:
            self._m[key] = fn()
        return self._m[key]

    # shared series
    @property
    def tr(self):
        return self.m("tr", lambda: pd.concat([self.h - self.l, (self.h - self.c.shift(1)).abs(),
                                               (self.l - self.c.shift(1)).abs()], axis=1).max(axis=1))

    def atr(self, n=14):
        return self.m(("atr", n), lambda: rma(self.tr, n))

    @property
    def hl2(self):
        return (self.h + self.l) / 2.0

    @property
    def tp(self):
        return (self.h + self.l + self.c) / 3.0

    def dirn(self, n=5, k=0.25):
        """direction of the last n bars: +1 / -1 when the move is more than k ATR, else 0."""
        d = self.c - self.c.shift(n)
        z = k * self.atr(14)
        return np.where(d > z, 1.0, np.where(d < -z, -1.0, 0.0))

    @property
    def vwap(self):
        """session VWAP: the exchange's average traded price where the feed gave it, else from the bars."""
        def f():
            pv = (self.tp * self.v).groupby(self.day).cumsum()
            vv = self.v.groupby(self.day).cumsum()
            own = pv / vv.replace(0.0, np.nan)
            return self.vw.where(np.isfinite(self.vw), own) if hasattr(self, "vw") else own
        return self.m("vwap", f)

    @property
    def cvd(self):
        return self.m("cvd", lambda: self.dv.fillna(0.0).groupby(self.day).cumsum().where(np.isfinite(self.dv)))


def _dayagg(T, col, how):
    """per-row value of the PREVIOUS session's aggregate of a column (NaN on the first session of the table)."""
    g = getattr(T, col).groupby(T.day)
    a = getattr(g, how)()
    return T.day.map(a.shift(1))


# ------------------------------------------------------------------------------------------------- momentum
@ind("macd", "momentum", "MACD 12-26-9", "histogram {:+.2f}")
def _macd(T):
    m = ema(T.c, 12) - ema(T.c, 26)
    h = m - ema(m, 9)
    z = 0.05 * T.atr(14)
    return st(h > z, h < -z, h), h


@ind("rsi", "momentum", "RSI 14", "{:.0f}")
def _rsi(T):
    r = T.m("rsi14", lambda: rsi_of(T.c, 14))
    return st(r > 55, r < 45, r), r


@ind("stochrsi", "momentum", "Stochastic RSI", "K {:.0f}")
def _stochrsi(T):
    r = T.m("rsi14", lambda: rsi_of(T.c, 14))
    lo, hi = ll(r, 14), hh(r, 14)
    k = sma(100.0 * (r - lo) / (hi - lo).replace(0.0, np.nan), 3)
    d = sma(k, 3)
    return st((k > d) & (k > 50), (k < d) & (k < 50), d), k


@ind("roc", "momentum", "Rate of change 10", "{:+.3f} %")
def _roc(T):
    r = 100.0 * (T.c / T.c.shift(10) - 1.0)
    z = 100.0 * 0.5 * T.atr(14) / T.c
    return st(r > z, r < -z, r), r


def _dmi(T, n=14):
    def f():
        up, dn = T.h.diff(), -T.l.diff()
        pdm = up.where((up > dn) & (up > 0), 0.0)
        mdm = dn.where((dn > up) & (dn > 0), 0.0)
        a = rma(T.tr, n).replace(0.0, np.nan)
        pdi, mdi = 100.0 * rma(pdm, n) / a, 100.0 * rma(mdm, n) / a
        adx = rma(100.0 * (pdi - mdi).abs() / (pdi + mdi).replace(0.0, np.nan), n)
        return pdi, mdi, adx
    return T.m(("dmi", n), f)


@ind("adx", "momentum", "ADX with DMI 14", "ADX {:.0f}")
def _adx(T):
    pdi, mdi, adx = _dmi(T)
    return st((adx >= 20) & (pdi > mdi), (adx >= 20) & (mdi > pdi), adx), adx


@ind("tsi", "momentum", "True strength index", "{:+.1f}")
def _tsi(T):
    m = T.c.diff()
    t = 100.0 * ema(ema(m, 25), 13) / ema(ema(m.abs(), 25), 13).replace(0.0, np.nan)
    s = ema(t, 7)
    return st((t > s) & (t > 0), (t < s) & (t < 0), t), t


@ind("cci", "momentum", "CCI 20", "{:+.0f}")
def _cci(T):
    tp = T.tp
    md = tp.rolling(20, min_periods=20).apply(lambda a: float(np.mean(np.abs(a - a.mean()))), raw=True)
    c = (tp - sma(tp, 20)) / (0.015 * md.replace(0.0, np.nan))
    return st(c > 100, c < -100, c), c


@ind("ao", "momentum", "Awesome oscillator", "{:+.2f}")
def _ao(T):
    a = sma(T.hl2, 5) - sma(T.hl2, 34)
    return st((a > 0) & (a > a.shift(1)), (a < 0) & (a < a.shift(1)), a), a


@ind("fisher", "momentum", "Fisher transform 9", "{:+.2f}")
def _fisher(T):
    x = T.hl2
    lo, hi = ll(x, 9), hh(x, 9)
    raw = (2.0 * ((x - lo) / (hi - lo).replace(0.0, np.nan) - 0.5)).to_numpy(float)
    f = np.full(T.n, np.nan)
    v = fz = 0.0
    for i in range(T.n):
        if raw[i] == raw[i]:
            v = max(-0.999, min(0.999, 0.33 * raw[i] + 0.67 * v))
            fz = 0.5 * math.log((1 + v) / (1 - v)) + 0.5 * fz
            f[i] = fz
    f = pd.Series(f)
    return st((f > f.shift(1)) & (f > 0), (f < f.shift(1)) & (f < 0), f), f


@ind("rmi", "momentum", "Relative momentum index", "{:.0f}")
def _rmi(T):
    d = T.c - T.c.shift(5)
    u, dn = rma(d.clip(lower=0), 14), rma((-d).clip(lower=0), 14)
    r = 100.0 - 100.0 / (1.0 + u / dn.replace(0.0, 1e-12))
    return st(r > 60, r < 40, d), r


@ind("cmo", "momentum", "Chande momentum 14", "{:+.0f}")
def _cmo(T):
    d = T.c.diff()
    su, sdn = d.clip(lower=0).rolling(14, min_periods=14).sum(), (-d).clip(lower=0).rolling(14, min_periods=14).sum()
    c = 100.0 * (su - sdn) / (su + sdn).replace(0.0, np.nan)
    return st(c > 20, c < -20, c), c


@ind("wavetrend", "momentum", "WaveTrend", "{:+.0f}")
def _wt(T):
    ap = T.tp
    esa = ema(ap, 10)
    d = ema((ap - esa).abs(), 10)
    w1 = ema((ap - esa) / (0.015 * d.replace(0.0, np.nan)), 21)
    w2 = sma(w1, 4)
    return st(w1 - w2 > 1, w1 - w2 < -1, w2), w1


@ind("stc", "momentum", "Schaff trend cycle", "{:.0f}")
def _stc(T):
    m = ema(T.c, 23) - ema(T.c, 50)
    k = 100.0 * (m - ll(m, 10)) / (hh(m, 10) - ll(m, 10)).replace(0.0, np.nan)
    d = k.ffill().ewm(alpha=0.5, adjust=False).mean()
    k2 = 100.0 * (d - ll(d, 10)) / (hh(d, 10) - ll(d, 10)).replace(0.0, np.nan)
    s = k2.ffill().ewm(alpha=0.5, adjust=False).mean()
    return st((s > 50) & (s > s.shift(1)), (s < 50) & (s < s.shift(1)), s), s


# ------------------------------------------------------------------------------------------------- volatility
def _bb(T, n=20, k=2.0):
    return T.m(("bb", n, k), lambda: (sma(T.c, n), sd(T.c, n)))


@ind("ttm", "volatility", "TTM squeeze", "momentum {:+.2f}")
def _ttm(T):
    mid, s = _bb(T)
    a = T.atr(20)
    on = (mid + 2 * s < ema(T.c, 20) + 1.5 * a) & (mid - 2 * s > ema(T.c, 20) - 1.5 * a)
    base = T.c - ((hh(T.h, 20) + ll(T.l, 20)) / 2.0 + mid) / 2.0
    mom = slope(base, 20) * 9.5 + sma(base, 20)
    return st(~on & (mom > 0), ~on & (mom < 0), mom), mom


@ind("bbw", "volatility", "Bollinger band width", "width rank {:.0%}")
def _bbw(T):
    mid, s = _bb(T)
    w = 4.0 * s / mid
    p = w.rolling(120, min_periods=60).rank(pct=True)
    d = T.dirn(5)
    return st((p >= 0.2) & (d > 0), (p >= 0.2) & (d < 0), p), p


@ind("donchian", "volatility", "Donchian channel 20", "{:+.1f} from the middle")
def _don(T):
    up, lo = hh(T.h, 20).shift(1), ll(T.l, 20).shift(1)
    mid = (up + lo) / 2.0
    return np.where(np.isfinite(mid), latch(T.c > up, T.c < lo, T.c > mid, T.c < mid), np.nan), T.c - mid


@ind("keltner", "volatility", "Keltner channel", "{:+.1f} from the middle")
def _kc(T):
    mid, a = ema(T.c, 20), T.atr(20)
    return np.where(np.isfinite(a), latch(T.c > mid + 2 * a, T.c < mid - 2 * a, T.c > mid, T.c < mid), np.nan), T.c - mid


@ind("atr_exp", "volatility", "ATR expansion", "short over long {:.2f}")
def _atrx(T):
    r = T.atr(5) / T.atr(20).replace(0.0, np.nan)
    d = T.dirn(5)
    return st((r > 1.2) & (d > 0), (r > 1.2) & (d < 0), r), r


@ind("atr_pct", "volatility", "ATR percentile", "rank {:.0%}")
def _atrp(T):
    p = T.atr(14).rolling(120, min_periods=60).rank(pct=True)
    d = T.dirn(10)
    return st((p > 0.75) & (d > 0), (p > 0.75) & (d < 0), p), p


@ind("chop", "volatility", "Choppiness index 14", "{:.0f}")
def _chop(T):
    c = 100.0 * np.log10(T.tr.rolling(14, min_periods=14).sum() / (hh(T.h, 14) - ll(T.l, 14)).replace(0.0, np.nan)) / math.log10(14)
    d = T.dirn(14)
    return st((c < 38.2) & (d > 0), (c < 38.2) & (d < 0), c), c


@ind("hv", "volatility", "Historical volatility", "short over long {:.2f}")
def _hv(T):
    r = np.log(T.c).diff()
    q = sd(r, 20) / sd(r, 100).replace(0.0, np.nan)
    d = T.dirn(10)
    return st((q > 1.2) & (d > 0), (q > 1.2) & (d < 0), q), q


@ind("nr7", "volatility", "NR4 / NR7 narrow range", "range {:.1f}")
def _nr7(T):
    rg = (T.h - T.l)
    nr = (rg <= ll(rg, 7)) | (rg <= ll(rg, 4))
    h, l, c, nrv = T.h.to_numpy(), T.l.to_numpy(), T.c.to_numpy(), nr.to_numpy(bool)
    ev = np.zeros(T.n)
    ref, age = None, 0
    for i in range(T.n):
        if ref is not None:
            age += 1
            if c[i] > ref[0]:
                ev[i], ref = 1.0, None
            elif c[i] < ref[1]:
                ev[i], ref = -1.0, None
            elif age > 5:
                ref = None
        if nrv[i]:
            ref, age = (h[i], l[i]), 0
    return np.where(np.isfinite(ll(rg, 7)), hold(ev, 5), np.nan), rg


@ind("volratio", "volatility", "Volatility ratio", "{:.2f}")
def _vr(T):
    r = T.tr / ema(T.tr, 14).shift(1).replace(0.0, np.nan)
    ev = np.where(r > 2.0, np.sign(T.c - T.o), 0.0)
    return np.where(np.isfinite(r), hold(ev, 5), np.nan), r


@ind("vortex", "volatility", "Vortex 14", "{:+.2f}")
def _vortex(T):
    vp = (T.h - T.l.shift(1)).abs().rolling(14, min_periods=14).sum()
    vm = (T.l - T.h.shift(1)).abs().rolling(14, min_periods=14).sum()
    t = T.tr.rolling(14, min_periods=14).sum().replace(0.0, np.nan)
    d = (vp - vm) / t
    return st(d > 0.05, d < -0.05, d), d


@ind("waddah", "volatility", "Waddah Attar explosion", "{:+.1f}")
def _wae(T):
    m = ema(T.c, 20) - ema(T.c, 40)
    t1 = (m - m.shift(1)) * 150.0
    _, s = _bb(T)
    e1 = 4.0 * s
    dead = rma(T.tr, 100) * 3.7
    return st((t1 > e1) & (t1 > dead), (-t1 > e1) & (-t1 > dead), e1), t1


@ind("rangefilter", "volatility", "Range filter", "{:+.1f} from the filter")
def _rf(T):
    c = T.c.ffill().to_numpy(float)
    rng = (ema(ema(T.c.diff().abs(), 100), 199) * 3.0).to_numpy(float)
    f = np.full(T.n, np.nan)
    up = np.zeros(T.n)
    dn = np.zeros(T.n)
    for i in range(T.n):
        if c[i] != c[i]:
            continue
        r = rng[i] if rng[i] == rng[i] else 0.0
        p = f[i - 1] if i and f[i - 1] == f[i - 1] else c[i]
        f[i] = max(p, c[i] - r) if c[i] > p else min(p, c[i] + r)
        if i:
            up[i] = up[i - 1] + 1 if f[i] > p else (0 if f[i] < p else up[i - 1])
            dn[i] = dn[i - 1] + 1 if f[i] < p else (0 if f[i] > p else dn[i - 1])
    return st((c > f) & (up > 0), (c < f) & (dn > 0), f), pd.Series(c - f)


# ------------------------------------------------------------------------------------------------- volume
def _vs_avg(x, n, T, k=0.1):
    e = ema(x, n)
    z = k * sd(x.diff(), 20)
    return st(x - e > z, x - e < -z, e + z), x - e


@ind("cvd", "volume", "Cumulative volume delta (tick rule)", "{:+,.0f} against its average")
def _cvd(T):
    return _vs_avg(T.cvd, 20, T)


@ind("rvol", "volume", "Relative volume", "{:.2f} times usual")
def _rvol(T):
    usual = T.v.groupby(T.tb).transform(lambda a: a.shift(1).expanding().mean())
    usual = usual.where(np.isfinite(usual) & (usual > 0), sma(T.v, 20).shift(1))
    r = T.v / usual.replace(0.0, np.nan)
    ev = np.where(r > 1.5, np.sign(T.c - T.o), 0.0)
    return np.where(np.isfinite(r), hold(ev, 3), np.nan), r


@ind("obv", "volume", "On-balance volume", "{:+,.0f} against its average")
def _obv(T):
    return _vs_avg((np.sign(T.c.diff()).fillna(0.0) * T.v).cumsum(), 20, T)


@ind("mfi", "volume", "Money flow index 14", "{:.0f}")
def _mfi(T):
    tp = T.tp
    mf = tp * T.v
    pos = mf.where(tp > tp.shift(1), 0.0).rolling(14, min_periods=14).sum()
    neg = mf.where(tp < tp.shift(1), 0.0).rolling(14, min_periods=14).sum()
    m = 100.0 - 100.0 / (1.0 + pos / neg.replace(0.0, 1e-9))
    return st(m > 60, m < 40, m), m


@ind("cmf", "volume", "Chaikin money flow 20", "{:+.2f}")
def _cmf(T):
    mfm = ((T.c - T.l) - (T.h - T.c)) / (T.h - T.l).replace(0.0, np.nan)
    c = (mfm.fillna(0.0) * T.v).rolling(20, min_periods=20).sum() / T.v.rolling(20, min_periods=20).sum().replace(0.0, np.nan)
    return st(c > 0.05, c < -0.05, c), c


@ind("adl", "volume", "Accumulation / distribution line", "{:+,.0f} against its average")
def _adl(T):
    mfm = ((T.c - T.l) - (T.h - T.c)) / (T.h - T.l).replace(0.0, np.nan)
    return _vs_avg((mfm.fillna(0.0) * T.v).cumsum(), 20, T)


@ind("volosc", "volume", "Volume oscillator", "{:+.0f} %")
def _volosc(T):
    o = 100.0 * (ema(T.v, 5) - ema(T.v, 20)) / ema(T.v, 20).replace(0.0, np.nan)
    d = T.dirn(5)
    return st((o > 0) & (d > 0), (o > 0) & (d < 0), o), o


@ind("force", "volume", "Force index 13", "{:+,.0f}")
def _force(T):
    raw = T.c.diff() * T.v
    f = ema(raw, 13)
    z = 0.1 * ema(raw.abs(), 13)
    return st(f > z, f < -z, f), f


@ind("eom", "volume", "Ease of movement 14", "{:+.3f}")
def _eom(T):
    e = (T.hl2.diff()) * (T.h - T.l) / (T.v / 1e4).replace(0.0, np.nan)
    s = sma(e.fillna(0.0), 14)
    z = 0.1 * sma(e.abs().fillna(0.0), 14)
    return st(s > z, s < -z, s), s


@ind("vpt", "volume", "Volume price trend", "{:+,.0f} against its average")
def _vpt(T):
    return _vs_avg((T.c.pct_change().fillna(0.0) * T.v).cumsum(), 20, T)


@ind("vsa", "volume", "Volume spread analysis", "close at {:.0%} of the bar")
def _vsa(T):
    rg = T.h - T.l
    pos = (T.c - T.l) / rg.replace(0.0, np.nan)
    hv, wide, narrow = T.v > 1.5 * sma(T.v, 20), rg > 1.3 * sma(rg, 20), rg < 0.7 * sma(rg, 20)
    up, dn = T.c > T.c.shift(1), T.c < T.c.shift(1)
    ev = np.where(hv & wide & up & (pos > 0.7), 1.0,                      # effort up, closes high
         np.where(hv & wide & dn & (pos < 0.3), -1.0,                     # effort down, closes low
         np.where(hv & up & (pos < 0.35), -1.0,                           # upthrust: high volume, up bar closes low
         np.where(hv & dn & (pos > 0.65), 1.0,                            # stopping volume: down bar closes high
         np.where(hv & narrow & up, -1.0, np.where(hv & narrow & dn, 1.0, 0.0))))))   # effort without result
    return np.where(np.isfinite(sma(T.v, 20)), hold(ev, 5), np.nan), pos


@ind("voldelta", "volume", "Volume delta (tick rule)", "{:+.0%} of the volume")
def _vdelta(T):
    r = ema(T.dv, 5) / ema(T.v, 5).replace(0.0, np.nan)
    return st(r > 0.1, r < -0.1, r), r


@ind("volz", "volume", "Volume Z-score", "{:+.1f}")
def _volz(T):
    z = (T.v - sma(T.v, 20).shift(1)) / sd(T.v, 20).shift(1).replace(0.0, np.nan)
    ev = np.where(z > 2.0, np.sign(T.c - T.o), 0.0)
    return np.where(np.isfinite(z), hold(ev, 3), np.nan), z


@ind("bettervol", "volume", "Better volume (climax bars)", "{:.2f} times usual")
def _bv(T):
    rg = (T.h - T.l)
    vr = T.v * rg
    clim = vr >= hh(vr, 20)
    ev = np.where(clim, np.sign(T.c - T.o), 0.0)
    return np.where(np.isfinite(hh(vr, 20)), hold(ev, 3), np.nan), T.v / sma(T.v, 20).replace(0.0, np.nan)


# ------------------------------------------------------------------------------------------------- trend
@ind("ema9_21", "trend", "EMA 9 against 21", "{:+.2f}")
def _e921(T):
    d = ema(T.c, 9) - ema(T.c, 21)
    z = 0.05 * T.atr(14)
    return st(d > z, d < -z, d), d


@ind("ema20_50", "trend", "EMA 20 against 50", "{:+.2f}")
def _e2050(T):
    d = ema(T.c, 20) - ema(T.c, 50)
    z = 0.05 * T.atr(14)
    return st(d > z, d < -z, d), d


@ind("ribbon", "trend", "EMA ribbon", "{:+.0f} of 7 in order")
def _ribbon(T):
    es = [ema(T.c, n) for n in (5, 8, 13, 21, 30, 40, 55, 75)]
    up = sum((es[i] > es[i + 1]).astype(float) for i in range(7))
    dn = sum((es[i] < es[i + 1]).astype(float) for i in range(7))
    return st(up >= 7, dn >= 7, T.c), up - dn


def _trail(T, up_band, dn_band):
    """the usual ratcheting trailing stop: +1 while the close holds above the rising lower band."""
    c, ub, lb = T.c.to_numpy(float), dn_band.to_numpy(float), up_band.to_numpy(float)
    d = np.full(T.n, np.nan)
    line = np.full(T.n, np.nan)
    s, fu, fl = 1.0, np.nan, np.nan
    for i in range(T.n):
        if not (c[i] == c[i] and ub[i] == ub[i] and lb[i] == lb[i]):
            continue
        pc = c[i - 1] if i and c[i - 1] == c[i - 1] else c[i]
        fl = lb[i] if not (fl == fl) or lb[i] > fl or pc < fl else fl
        fu = ub[i] if not (fu == fu) or ub[i] < fu or pc > fu else fu
        if s > 0 and c[i] < fl:
            s = -1.0
        elif s < 0 and c[i] > fu:
            s = 1.0
        d[i], line[i] = s, (fl if s > 0 else fu)
    return d, pd.Series(c - line)


@ind("supertrend", "trend", "Supertrend 10, 3", "{:+.1f} from the line")
def _supertrend(T):
    a = T.atr(10)
    return _trail(T, T.hl2 - 3 * a, T.hl2 + 3 * a)


@ind("vwap", "trend", "Session VWAP", "{:+.1f} from VWAP")
def _vwap(T):
    d = T.c - T.vwap
    z = 0.15 * T.atr(14)
    return st(d > z, d < -z, d), d


@ind("avwap5", "trend", "Five-day anchored VWAPs", "{:+.1f} from the nearer one")
def _avwap5(T):
    """above both the AVWAP from the five-day low and the one from the five-day high = bullish; below both = bearish."""
    lo_at, hi_at = T.pri.get("lo_at"), T.pri.get("hi_at")
    pv, vv = (T.tp * T.v).fillna(0.0).cumsum(), T.v.fillna(0.0).cumsum()

    def av(at):
        if at is None:
            return pd.Series(np.full(T.n, np.nan))
        a = (pv - (pv.iloc[at - 1] if at > 0 else 0.0)) / (vv - (vv.iloc[at - 1] if at > 0 else 0.0)).replace(0.0, np.nan)
        a.iloc[:at] = np.nan
        return a
    # anchors from earlier sessions (fixed for the day) so the line is causal; today's own extremes join when they form
    h, l = T.h.to_numpy(float), T.l.to_numpy(float)
    a_lo, a_hi = av(lo_at).to_numpy(float).copy(), av(hi_at).to_numpy(float).copy()
    if lo_at is not None and hi_at is not None:
        ml, mh = l[lo_at], h[hi_at]
        pvn, vvn = pv.to_numpy(float), vv.to_numpy(float)
        cl, ch = lo_at, hi_at
        for i in range(T.d0, T.n):
            if l[i] == l[i] and l[i] < ml:
                ml, cl = l[i], i
            if h[i] == h[i] and h[i] > mh:
                mh, ch = h[i], i
            for at, arr in ((cl, a_lo), (ch, a_hi)):
                den = vvn[i] - (vvn[at - 1] if at > 0 else 0.0)
                arr[i] = (pvn[i] - (pvn[at - 1] if at > 0 else 0.0)) / den if den > 0 else np.nan
    c = T.c.to_numpy(float)
    near = np.where(np.abs(c - a_lo) < np.abs(c - a_hi), c - a_lo, c - a_hi)
    return st((c > a_lo) & (c > a_hi), (c < a_lo) & (c < a_hi), a_lo + a_hi), pd.Series(near)


def _slope_state(T, line, k=0.03):
    d = line.diff(3)
    z = k * T.atr(14) * 3
    return st((d > z) & (T.c > line), (d < -z) & (T.c < line), d), T.c - line


@ind("hma", "trend", "Hull moving average 21", "{:+.1f} from the line")
def _hma(T):
    return _slope_state(T, wma(2 * wma(T.c, 10) - wma(T.c, 21), 4))


@ind("kama", "trend", "Kaufman adaptive average", "{:+.1f} from the line")
def _kama(T):
    c = T.c.ffill().to_numpy(float)
    ch = np.abs(c - np.roll(c, 10))
    vol = pd.Series(np.abs(np.diff(c, prepend=c[0]))).rolling(10, min_periods=10).sum().to_numpy(float)
    k = np.full(T.n, np.nan)
    p = np.nan
    for i in range(T.n):
        if c[i] != c[i]:
            continue
        if i < 10 or not (vol[i] == vol[i]) or p != p:
            p = c[i]
        else:
            er = ch[i] / vol[i] if vol[i] > 0 else 0.0
            sc = (er * (2 / 3.0 - 2 / 31.0) + 2 / 31.0) ** 2
            p = p + sc * (c[i] - p)
        k[i] = p
    return _slope_state(T, pd.Series(k), 0.02)


@ind("alma", "trend", "Arnaud Legoux average 21", "{:+.1f} from the line")
def _alma(T):
    n, off, sig = 21, 0.85, 6.0
    m, s = off * (n - 1), n / sig
    w = np.exp(-((np.arange(n) - m) ** 2) / (2 * s * s))
    w /= w.sum()
    return _slope_state(T, T.c.rolling(n, min_periods=n).apply(lambda a: float(np.dot(a, w)), raw=True))


@ind("ichimoku", "trend", "Ichimoku cloud", "{:+.1f} from the cloud")
def _ichi(T):
    ten = (hh(T.h, 9) + ll(T.l, 9)) / 2.0
    kij = (hh(T.h, 26) + ll(T.l, 26)) / 2.0
    a = ((ten + kij) / 2.0).shift(26)
    b = ((hh(T.h, 52) + ll(T.l, 52)) / 2.0).shift(26)
    top, bot = np.maximum(a, b), np.minimum(a, b)
    d = np.where(T.c > top, T.c - top, np.where(T.c < bot, T.c - bot, 0.0))
    return st((T.c > top) & (ten > kij), (T.c < bot) & (ten < kij), a + b), pd.Series(d)


@ind("psar", "trend", "Parabolic SAR", "{:+.1f} from the dots")
def _psar(T):
    h, l = T.h.to_numpy(float), T.l.to_numpy(float)
    d = np.full(T.n, np.nan)
    sar = np.full(T.n, np.nan)
    s, ep, af, p, started = 1.0, np.nan, 0.02, np.nan, False
    for i in range(T.n):
        if not (h[i] == h[i] and l[i] == l[i]):
            continue
        if not started:
            s, ep, p, af, started = 1.0, h[i], l[i], 0.02, True
        else:
            p = p + af * (ep - p)
            if s > 0:
                if l[i] < p:
                    s, p, ep, af = -1.0, ep, l[i], 0.02
                elif h[i] > ep:
                    ep, af = h[i], min(0.2, af + 0.02)
            else:
                if h[i] > p:
                    s, p, ep, af = 1.0, ep, h[i], 0.02
                elif l[i] < ep:
                    ep, af = l[i], min(0.2, af + 0.02)
        d[i], sar[i] = s, p
    return d, T.c - pd.Series(sar)


@ind("tema", "trend", "TEMA and DEMA 20", "{:+.1f} from TEMA")
def _tema(T):
    e1 = ema(T.c, 20)
    e2 = ema(e1, 20)
    e3 = ema(e2, 20)
    dema, tema = 2 * e1 - e2, 3 * e1 - 3 * e2 + e3
    z = 0.05 * T.atr(14)
    return st((tema - dema > z) & (tema > tema.shift(1)), (tema - dema < -z) & (tema < tema.shift(1)), e3), T.c - tema


@ind("halftrend", "trend", "HalfTrend", "{:+.1f} from the line")
def _half(T):
    amp = 2
    hp, lp = hh(T.h, amp).to_numpy(float), ll(T.l, amp).to_numpy(float)
    hm, lm = sma(T.h, amp).to_numpy(float), sma(T.l, amp).to_numpy(float)
    c, h, l = T.c.to_numpy(float), T.h.to_numpy(float), T.l.to_numpy(float)
    d = np.full(T.n, np.nan)
    line = np.full(T.n, np.nan)
    tr, mx, mn, up, dn = 0, np.nan, np.nan, np.nan, np.nan
    for i in range(1, T.n):
        if not (hp[i] == hp[i] and hm[i] == hm[i] and c[i] == c[i]):
            continue
        if mx != mx:
            mx, mn = l[i - 1], h[i - 1]
        if tr == 0:
            mx = max(lp[i], mx)
            if hm[i] < mx and c[i] < l[i - 1]:
                tr, mn = 1, hp[i]
        else:
            mn = min(hp[i], mn)
            if lm[i] > mn and c[i] > h[i - 1]:
                tr, mx = 0, lp[i]
        if tr == 0:
            up = mx if up != up else max(mx, up)
            dn = np.nan
            line[i] = up
        else:
            dn = mn if dn != dn else min(mn, dn)
            up = np.nan
            line[i] = dn
        d[i] = 1.0 if tr == 0 else -1.0
    return d, T.c - pd.Series(line)


@ind("utbot", "trend", "UT Bot trailing stop", "{:+.1f} from the stop")
def _ut(T):
    c, a = T.c.to_numpy(float), T.atr(10).to_numpy(float)
    stop = np.full(T.n, np.nan)
    p = np.nan
    for i in range(T.n):
        if not (c[i] == c[i] and a[i] == a[i]):
            continue
        pc = c[i - 1] if i and c[i - 1] == c[i - 1] else c[i]
        if p != p:
            p = c[i] - a[i]
        elif c[i] > p and pc > p:
            p = max(p, c[i] - a[i])
        elif c[i] < p and pc < p:
            p = min(p, c[i] + a[i])
        else:
            p = c[i] - a[i] if c[i] > p else c[i] + a[i]
        stop[i] = p
    return st(c > stop, c < stop, stop), pd.Series(c - stop)


@ind("ssl", "trend", "SSL channel 10", "{:+.1f} from the channel")
def _ssl(T):
    sh, sl = sma(T.h, 10), sma(T.l, 10)
    s = latch(T.c > sh, T.c < sl, T.c >= sl, T.c <= sh)
    return np.where(np.isfinite(sh), s, np.nan), T.c - (sh + sl) / 2.0


@ind("chandelier", "trend", "Chandelier exit 22, 3", "{:+.1f} from the stop")
def _chand(T):
    a = T.atr(22)
    return _trail(T, hh(T.h, 22) - 3 * a, ll(T.l, 22) + 3 * a)


@ind("linreg", "trend", "Linear regression channel 50", "slope {:+.2f} a bar")
def _linreg(T):
    sl = slope(T.c, 50)
    resid = sd(T.c - (sma(T.c, 50)), 50)
    t = sl * 50.0 / resid.replace(0.0, np.nan)
    return st(t > 1.5, t < -1.5, t), sl


@ind("pivot_st", "trend", "Pivot point Supertrend", "{:+.1f} from the line")
def _pst(T):
    k = 2
    h, l = T.h.to_numpy(float), T.l.to_numpy(float)
    cen = np.full(T.n, np.nan)
    p = np.nan
    for i in range(2 * k, T.n):
        j = i - k
        w_h, w_l = h[i - 2 * k:i + 1], l[i - 2 * k:i + 1]
        pv = np.nan
        if np.isfinite(w_h).all() and h[j] >= w_h.max():
            pv = h[j]
        elif np.isfinite(w_l).all() and l[j] <= w_l.min():
            pv = l[j]
        if pv == pv:
            p = pv if p != p else (2 * p + pv) / 3.0
        cen[i] = p
    cen = pd.Series(cen)
    a = T.atr(10)
    return _trail(T, cen - 3 * a, cen + 3 * a)


# ------------------------------------------------------------------------------------------------- divergences
def _swings(T, k=3):
    """confirmed swing highs and lows (k bars either side); known k bars late, which is when they are used."""
    def f():
        h, l = T.h.to_numpy(float), T.l.to_numpy(float)
        sh, sl = [], []          # (bar confirmed, bar of the swing, price)
        for i in range(2 * k, T.n):
            j = i - k
            wh, wl = h[i - 2 * k:i + 1], l[i - 2 * k:i + 1]
            if np.isfinite(wh).all() and h[j] >= wh.max() and (wh == h[j]).sum() == 1:
                sh.append((i, j, h[j]))
            if np.isfinite(wl).all() and l[j] <= wl.min() and (wl == l[j]).sum() == 1:
                sl.append((i, j, l[j]))
        return sh, sl
    return T.m(("sw", k), f)


def _diverge(T, osc, hidden=False, span=60, keep=10):
    sh, sl = _swings(T)
    o = S(osc).to_numpy(float)
    ev = np.zeros(T.n)
    for arr, sg in ((sl, 1.0), (sh, -1.0)):
        for a, b in zip(arr, arr[1:]):
            if b[1] - a[1] > span or not (o[a[1]] == o[a[1]] and o[b[1]] == o[b[1]]):
                continue
            lower_price = b[2] < a[2]
            higher_osc = o[b[1]] > o[a[1]]
            if sg > 0:       # at lows: regular = lower low in price, higher low in the oscillator; hidden = the reverse
                hit = (lower_price and higher_osc) if not hidden else ((not lower_price) and (not higher_osc))
            else:            # at highs: regular = higher high in price, lower high in the oscillator
                hit = ((not lower_price) and (not higher_osc)) if not hidden else (lower_price and higher_osc)
                hit = hit and b[2] != a[2]
            if hit:
                ev[b[0]] = sg
    return np.where(np.isfinite(o), hold(ev, keep), np.nan), S(osc)


@ind("div_rsi", "diverge", "RSI divergence", "RSI {:.0f}")
def _div_rsi(T):
    return _diverge(T, T.m("rsi14", lambda: rsi_of(T.c, 14)))


@ind("div_rsi_h", "diverge", "RSI hidden divergence", "RSI {:.0f}")
def _div_rsi_h(T):
    return _diverge(T, T.m("rsi14", lambda: rsi_of(T.c, 14)), hidden=True)


@ind("div_macd", "diverge", "MACD divergence", "histogram {:+.2f}")
def _div_macd(T):
    m = ema(T.c, 12) - ema(T.c, 26)
    return _diverge(T, m - ema(m, 9))


@ind("div_obv", "diverge", "OBV divergence", "{:+,.0f}")
def _div_obv(T):
    return _diverge(T, (np.sign(T.c.diff()).fillna(0.0) * T.v).cumsum())


@ind("div_cvd", "diverge", "Delta divergence (CVD, tick rule)", "{:+,.0f}")
def _div_cvd(T):
    return _diverge(T, T.cvd)


@ind("div_mfi", "diverge", "MFI divergence", "MFI {:.0f}")
def _div_mfi(T):
    tp = T.tp
    mf = tp * T.v
    pos = mf.where(tp > tp.shift(1), 0.0).rolling(14, min_periods=14).sum()
    neg = mf.where(tp < tp.shift(1), 0.0).rolling(14, min_periods=14).sum()
    return _diverge(T, 100.0 - 100.0 / (1.0 + pos / neg.replace(0.0, 1e-9)))


# ------------------------------------------------------------------------------------------------- levels
def _band(T, up, dn, val=None):
    """above the upper level = bullish, below the lower = bearish, between = sideways."""
    up, dn = S(up), S(dn)
    v = np.where(T.c > up, T.c - up, np.where(T.c < dn, T.c - dn, 0.0)) if val is None else val
    return st(T.c > up, T.c < dn, up + dn), pd.Series(v)


def _prev(T):
    def f():
        H, L, C = _dayagg(T, "h", "max"), _dayagg(T, "l", "min"), _dayagg(T, "c", "last")
        if T.pri.get("pdh") is not None:
            first = (T.day == T.day.iloc[0]) if T.d0 > 0 else pd.Series(np.zeros(T.n, bool))
            today = T.day == T.day.iloc[-1]
            H, L, C = (x.where(~today, T.pri[k]) for x, k in ((H, "pdh"), (L, "pdl"), (C, "pdc")))
        return H, L, C
    return T.m("prev", f)


@ind("pivots", "levels", "Classic pivot points", "{:+.1f} past R1 / S1")
def _piv(T):
    H, L, C = _prev(T)
    P = (H + L + C) / 3.0
    return _band(T, 2 * P - L, 2 * P - H)


@ind("camarilla", "levels", "Camarilla H4 / L4", "{:+.1f} past H4 / L4")
def _cam(T):
    H, L, C = _prev(T)
    r = (H - L) * 1.1
    return _band(T, C + r / 2.0, C - r / 2.0)


@ind("cpr", "levels", "Central pivot range", "{:+.1f} outside the range")
def _cpr(T):
    H, L, C = _prev(T)
    P, bc = (H + L + C) / 3.0, (H + L) / 2.0
    tc = 2 * P - bc
    return _band(T, np.maximum(tc, bc), np.minimum(tc, bc))


@ind("fib", "levels", "Fibonacci position in today's range", "at {:.0%} of the range")
def _fib(T):
    hi, lo = T.h.groupby(T.day).cummax(), T.l.groupby(T.day).cummin()
    pos = (T.c - lo) / (hi - lo).replace(0.0, np.nan)
    ok = (T.tb >= 30) & ((hi - lo) > 2 * T.atr(14))
    return np.where(ok, st(pos > 0.618, pos < 0.382, pos), np.nan), pos


@ind("pdhl", "levels", "Previous day's high and low", "{:+.1f} outside")
def _pdhl(T):
    H, L, _ = _prev(T)
    return _band(T, H, L)


@ind("pwhl", "levels", "Five-session high and low", "{:+.1f} outside")
def _pwhl(T):
    n = np.full(T.n, np.nan)
    hi, lo = n.copy(), n.copy()
    if T.pri.get("pwh") is not None:
        hi[T.d0:], lo[T.d0:] = T.pri["pwh"], T.pri["pwl"]
    return _band(T, hi, lo)


@ind("orb", "levels", "Opening range (first 15 minutes)", "{:+.1f} outside")
def _orb(T):
    first = T.tb < 15
    hi = T.h.where(first).groupby(T.day).transform("max")
    lo = T.l.where(first).groupby(T.day).transform("min")
    return _band(T, hi.where(~first), lo.where(~first))


@ind("fractal", "levels", "Williams fractals", "{:+.1f} past the last fractal")
def _fractal(T):
    sh, sl = _swings(T, 2)
    up, dn = np.full(T.n, np.nan), np.full(T.n, np.nan)
    for i, _, p in sh:
        up[i] = p
    for i, _, p in sl:
        dn[i] = p
    return _band(T, pd.Series(up).ffill(), pd.Series(dn).ffill())


def _zones(T, kind):
    """kind 'ob': the last opposite candle before a displacement bar (body > 1.5 ATR that takes out the prior
    3-bar extreme). kind 'fvg': a three-bar gap. kind 'sd': a base of 3+ narrow bars before a displacement.
    The state is the side of the newest zone that price has not closed through."""
    o, h, l, c = (x.to_numpy(float) for x in (T.o, T.h, T.l, T.c))
    a = T.atr(14).to_numpy(float)
    out = np.zeros(T.n)
    val = np.full(T.n, np.nan)
    z = None                     # (side, low, high)
    for i in range(4, T.n):
        if not (c[i] == c[i] and a[i] == a[i] and a[i] > 0):
            out[i] = np.nan
            continue
        new = None
        body = c[i] - o[i]
        if kind == "fvg":
            if l[i] > h[i - 2] and l[i] - h[i - 2] > 0.25 * a[i]:
                new = (1.0, h[i - 2], l[i])
            elif h[i] < l[i - 2] and l[i - 2] - h[i] > 0.25 * a[i]:
                new = (-1.0, h[i], l[i - 2])
        else:
            disp_up = body > 1.5 * a[i] and c[i] > np.nanmax(h[i - 3:i])
            disp_dn = -body > 1.5 * a[i] and c[i] < np.nanmin(l[i - 3:i])
            if kind == "ob" and (disp_up or disp_dn):
                for j in range(i - 1, max(i - 6, 0), -1):
                    if disp_up and c[j] < o[j]:
                        new = (1.0, l[j], h[j])
                        break
                    if disp_dn and c[j] > o[j]:
                        new = (-1.0, l[j], h[j])
                        break
            if kind == "sd" and (disp_up or disp_dn):
                w = slice(i - 3, i)
                if np.nanmax(h[w]) - np.nanmin(l[w]) < 1.5 * a[i]:
                    new = (1.0 if disp_up else -1.0, np.nanmin(l[w]), np.nanmax(h[w]))
        if new is not None:
            z = new
        if z is not None and ((z[0] > 0 and c[i] < z[1]) or (z[0] < 0 and c[i] > z[2])):
            z = None                                           # closed through: the zone is spent
        if z is not None:
            out[i] = z[0]
            val[i] = c[i] - (z[2] if z[0] > 0 else z[1])
    return out, pd.Series(val)


@ind("orderblock", "levels", "Order blocks", "{:+.1f} from the block")
def _ob(T):
    return _zones(T, "ob")


@ind("fvg", "levels", "Fair value gaps", "{:+.1f} from the gap")
def _fvg(T):
    return _zones(T, "fvg")


@ind("supplydemand", "levels", "Supply and demand zones", "{:+.1f} from the zone")
def _sdz(T):
    return _zones(T, "sd")


BIN = 5.0


def _profile(T):
    """today's developing volume profile and time profile on 5-point bins, bar by bar (bars 0..b), and the previous
    session's finished one. Returns arrays over the table: poc, vah, val, tpoc, tvah, tval, node (volume at the
    current bin over the average bin)."""
    def f():
        out = {k: np.full(T.n, np.nan) for k in ("poc", "vah", "val", "tpoc", "tvah", "tval", "node")}
        c, v, day = T.c.to_numpy(float), T.v.fillna(0.0).to_numpy(float), T.day.to_numpy()
        ok = np.isfinite(c)
        if not ok.any():
            return out
        base = math.floor(np.nanmin(T.l.to_numpy(float)) / BIN) - 2
        nb = int(math.ceil(np.nanmax(T.h.to_numpy(float)) / BIN) - base) + 4
        idx = np.where(ok, np.floor(np.nan_to_num(c) / BIN) - base, 0).astype(int)

        def area(hist):
            tot = hist.sum()
            if tot <= 0:
                return np.nan, np.nan, np.nan
            p = int(hist.argmax())
            lo = hi = p
            acc = hist[p]
            while acc < 0.7 * tot and (lo > 0 or hi < nb - 1):
                a = hist[lo - 1] if lo > 0 else -1.0
                b = hist[hi + 1] if hi < nb - 1 else -1.0
                if b >= a:
                    hi += 1
                    acc += hist[hi]
                else:
                    lo -= 1
                    acc += hist[lo]
            return (p + base + 0.5) * BIN, (hi + base + 1) * BIN, (lo + base) * BIN
        hv = np.zeros(nb)
        ht = np.zeros(nb)
        cur = None
        for i in range(T.n):
            if day[i] != cur:
                cur = day[i]
                hv[:] = 0.0
                ht[:] = 0.0
            if ok[i]:
                hv[idx[i]] += v[i]
                ht[idx[i]] += 1.0
                if i >= T.d0:                                  # bar-by-bar only for today (cost)
                    out["poc"][i], out["vah"][i], out["val"][i] = area(hv)
                    out["tpoc"][i], out["tvah"][i], out["tval"][i] = area(ht)
                    used = hv[hv > 0]
                    out["node"][i] = hv[idx[i]] / used.mean() if len(used) >= 5 else np.nan
        return out
    return T.m("profile", f)


@ind("poc", "levels", "Volume point of control", "{:+.1f} from the POC")
def _poc(T):
    p = pd.Series(_profile(T)["poc"])
    z = 0.5 * T.atr(14) + BIN
    d = T.c - p
    return st(d > z, d < -z, np.where(T.tb >= 20, p, np.nan)), d


@ind("valuearea", "levels", "Value area high and low", "{:+.1f} outside the value area")
def _va(T):
    P = _profile(T)
    ok = np.where(T.tb >= 20, 1.0, np.nan)
    return _band(T, P["vah"] * ok, P["val"] * ok)


@ind("nodes", "levels", "High and low volume nodes", "{:.2f} of the average bin")
def _nodes(T):
    nd = pd.Series(_profile(T)["node"])
    d = T.dirn(5)
    ok = np.where(T.tb >= 30, nd, np.nan)
    return st((nd < 0.5) & (d > 0), (nd < 0.5) & (d < 0), ok), nd


@ind("mprofile", "levels", "Market profile (time at price)", "{:+.1f} outside the time value area")
def _mp(T):
    P = _profile(T)
    ok = np.where(T.tb >= 30, 1.0, np.nan)
    return _band(T, P["tvah"] * ok, P["tval"] * ok)


@ind("vwapbands", "levels", "VWAP bands (one deviation)", "{:+.1f} outside the bands")
def _vwb(T):
    vw = T.vwap
    dev = ((T.tp - vw) ** 2 * T.v).groupby(T.day).cumsum() / T.v.groupby(T.day).cumsum().replace(0.0, np.nan)
    s = np.sqrt(dev)
    ok = np.where(T.tb >= 15, 1.0, np.nan)
    return _band(T, (vw + s) * ok, (vw - s) * ok)


@ind("swingliq", "levels", "Swing liquidity sweeps", "{:+.1f} from the swept level")
def _sweepstate(T):
    ev, lvl = sweep_events(T)
    return np.where(np.isfinite(T.atr(14)), hold(ev, 10), np.nan), T.c - pd.Series(lvl).ffill()


def sweep_events(T, k=3):
    """a bar trades through the last confirmed swing low and CLOSES back above it = +1 (stops below were taken and
    price came back); the mirror at a swing high = -1. Returns the events and the level swept."""
    def f():
        sh, sl = _swings(T, k)
        h, l, c = T.h.to_numpy(float), T.l.to_numpy(float), T.c.to_numpy(float)
        up, dn = np.full(T.n, np.nan), np.full(T.n, np.nan)
        for i, _, p in sh:
            up[i] = p
        for i, _, p in sl:
            dn[i] = p
        up, dn = pd.Series(up).ffill().shift(1).to_numpy(), pd.Series(dn).ffill().shift(1).to_numpy()
        ev = np.zeros(T.n)
        lvl = np.full(T.n, np.nan)
        lo = (l < dn) & (c > dn)
        hi = (h > up) & (c < up)
        ev[lo & ~hi] = 1.0
        ev[hi & ~lo] = -1.0
        lvl[lo] = dn[lo]
        lvl[hi] = up[hi]
        return ev, lvl
    return T.m(("sweep", k), f)


# ------------------------------------------------------------------------------------------------- order flow
@ind("obi", "flow", "Order book imbalance (and microprice)", "{:+.2f}")
def _obi(T):
    r = ema((T.bq - T.aq) / (T.bq + T.aq).replace(0.0, np.nan), 3)
    return st(r > 0.15, r < -0.15, r), r


@ind("ofi", "flow", "Order flow imbalance (approximate)", "{:+.2f}")
def _ofi(T):
    """per minute: the change of the best bid size less the change of the best ask size, plus the size that a price
    move uncovered, over the usual size. The feed gives sizes and the mid once a second, not every book event."""
    e = (T.bq.diff() - T.aq.diff()) + np.sign(T.c.diff()).fillna(0.0) * (T.bq + T.aq) / 2.0
    r = ema(e, 5) / ema((T.bq + T.aq) / 2.0, 30).replace(0.0, np.nan)
    return st(r > 0.2, r < -0.2, r), r


@ind("stacked", "flow", "Stacked imbalances", "{:+.0f} minutes in a row")
def _stacked(T):
    r = (T.dv / T.v.replace(0.0, np.nan)).to_numpy(float)
    run = np.zeros(T.n)
    for i in range(T.n):
        s = 1.0 if r[i] > 0.3 else (-1.0 if r[i] < -0.3 else 0.0)
        p = run[i - 1] if i else 0.0
        run[i] = (p + s if (p * s > 0) else s) if s else 0.0
    return st(run >= 3, run <= -3, T.dv), pd.Series(run)


@ind("absorption", "flow", "Absorption", "delta {:+.0%} of the volume")
def _absorb(T):
    return np.where(np.isfinite(T.dv), hold(absorb_events(T), 5), np.nan), T.dv / T.v.replace(0.0, np.nan)


def absorb_events(T):
    """heavy one-sided volume that does not move price: sellers hit the bid on big volume and the bar does not close
    lower = +1 (absorbed by buyers); the mirror = -1."""
    r = T.dv / T.v.replace(0.0, np.nan)
    hv = T.v > 1.5 * sma(T.v, 20).shift(1)
    z = 0.1 * T.atr(14)
    ev = np.where(hv & (r < -0.3) & (T.c - T.o > -z), 1.0, np.where(hv & (r > 0.3) & (T.c - T.o < z), -1.0, 0.0))
    return ev


@ind("exhaustion", "flow", "Exhaustion", "volume {:.2f} of the push")
def _exh(T):
    ev = exhaust_events(T)
    return np.where(np.isfinite(sma(T.v, 20)), hold(ev, 5), np.nan), T.v / sma(T.v, 5).shift(1).replace(0.0, np.nan)


def exhaust_events(T):
    """a new 20-bar high made on shrinking volume and shrinking buying = -1 (buyers running out); mirror = +1."""
    v3, d3 = sma(T.v, 3), sma(T.dv, 3)
    newh, newl = T.h >= hh(T.h, 20), T.l <= ll(T.l, 20)
    weak_v = v3 < 0.7 * v3.shift(5)
    return np.where(newh & weak_v & (d3 < d3.shift(5)), -1.0, np.where(newl & weak_v & (d3 > d3.shift(5)), 1.0, 0.0))


@ind("arrival", "flow", "Trade arrival rate (active seconds)", "{:.0f} of 60 seconds traded")
def _arrival(T):
    usual = sma(T.act, 30).shift(1)
    d = T.dirn(3)
    hot = T.act > np.minimum(usual * 1.25, 58.0)
    return st(hot & (d > 0), hot & (d < 0), usual), T.act


@ind("liqpull", "flow", "Liquidity withdrawal", "bid {:+.0%} against ask, of usual size")
def _liq(T):
    ub, ua = sma(T.bq, 30).shift(1), sma(T.aq, 30).shift(1)
    rb, ra = ema(T.bq, 3) / ub.replace(0.0, np.nan), ema(T.aq, 3) / ua.replace(0.0, np.nan)
    return st((ra < 0.6) & (rb > 0.85), (rb < 0.6) & (ra > 0.85), ub), rb - ra


@ind("sweepflow", "flow", "Aggressive sweeps", "largest second {:.1f} times usual")
def _swf(T):
    r = T.burst / sma(T.burst, 30).shift(1).replace(0.0, np.nan)
    ev = np.where(r > 3.0, np.sign(T.bdir), 0.0)
    return np.where(np.isfinite(r), hold(ev, 3), np.nan), r


@ind("impact", "flow", "Price impact per unit of volume", "{:.2f} times usual")
def _impact(T):
    lam = (T.c - T.o).abs() / T.v.replace(0.0, np.nan)
    r = ema(lam, 5) / sma(lam, 60).shift(1).replace(0.0, np.nan)
    d = T.dirn(5)
    return st((r > 1.5) & (d > 0), (r > 1.5) & (d < 0), r), r


# ------------------------------------------------------------------------------------------------- options
@ind("premratio", "options", "Call / put premium ratio", "5-minute change {:+.1%}")
def _pr(T):
    r = np.log((T.cpx / T.ppx).where((T.cpx > 0) & (T.ppx > 0)))
    d = r.diff(5)
    return st(d > 0.04, d < -0.04, d), d


@ind("premvel", "options", "Premium velocity (calls less puts)", "{:+.1f} points in 5 minutes")
def _pv(T):
    d = (T.cep - T.pep).diff(5)
    z = 0.5 * T.atr(14)
    return st(d > z, d < -z, d), d


@ind("premacc", "options", "Premium acceleration", "{:+.1f}")
def _pa(T):
    vel = (T.cep - T.pep).diff(3)
    acc = vel - vel.shift(3)
    z = 0.4 * T.atr(14)
    return st((acc > z) & (vel > 0), (acc < -z) & (vel < 0), acc), acc


@ind("doi", "options", "Change in open interest (puts less calls)", "{:+.2%} of the open interest in 15 minutes")
def _doi(T):
    """put writers adding more than call writers reads as support under the market (the usual reading; an
    assumption: the tape does not say who wrote)."""
    d = (T.peoi.diff(15) - T.ceoi.diff(15)) / (T.peoi + T.ceoi).replace(0.0, np.nan)
    return st(d > 0.01, d < -0.01, d), d


@ind("pcr", "options", "Put / call ratio of open interest", "{:.2f}")
def _pcr(T):
    p = T.peoi / T.ceoi.replace(0.0, np.nan)
    return st(p > 1.2, p < 0.8, p), p


@ind("pcr_roc", "options", "Put / call ratio, rate of change", "{:+.3f} in 15 minutes")
def _pcrr(T):
    d = (T.peoi / T.ceoi.replace(0.0, np.nan)).diff(15)
    return st(d > 0.02, d < -0.02, d), d


@ind("straddle", "options", "Straddle momentum", "{:+.1f} points in 10 minutes")
def _strd(T):
    d = T.strd.diff(10)
    m = T.dirn(10)
    z = 0.5 * T.atr(14)
    return st((d > z) & (m > 0), (d > z) & (m < 0), d), d


@ind("ivexp", "options", "Implied volatility expansion", "{:+.2f} vol points in 10 minutes")
def _ive(T):
    d = T.iv.diff(10)
    m = T.dirn(10)
    return st((d > 0.25) & (m > 0), (d > 0.25) & (m < 0), d), d


@ind("skew", "options", "Skew (put IV less call IV)", "{:+.2f} vol points in 15 minutes")
def _skew(T):
    d = (T.ivp - T.ivc).diff(15)
    return st(d < -0.3, d > 0.3, d), d


@ind("dadj", "options", "Delta-adjusted premium momentum", "{:+.1f} points beyond the future's move")
def _dadj(T):
    d = T.dadj.rolling(5, min_periods=5).sum()
    z = 0.3 * T.atr(14)
    return st(d > z, d < -z, d), d


@ind("gex", "options", "Gamma exposure (dealers assumed long calls, short puts)", "{:+.2f}")
def _gex(T):
    """positive = dealers sell rises and buy dips, the market pins = sideways; negative = moves feed themselves, and
    the reading takes the direction of the move. Rests on the assumption in the name."""
    g = T.gex
    d = T.dirn(5)
    return st((g < 0) & (d > 0), (g < 0) & (d < 0), g), g


@ind("synfut", "options", "Synthetic future against the future", "{:+.1f} points in 5 minutes")
def _syn(T):
    d = (T.syn - T.c).diff(5)
    return st(d > 1.5, d < -1.5, d), d


@ind("breadth", "options", "Option chain breadth", "{:+.0%}")
def _brd(T):
    b = ema(T.brd, 3)
    return st(b > 0.4, b < -0.4, b), b


@ind("premz", "options", "Premium Z-score", "{:+.1f}")
def _pz(T):
    x = (T.cep - T.pep).diff()
    z = (x - sma(x, 60).shift(1)) / sd(x, 60).shift(1).replace(0.0, np.nan)
    ev = np.where(z > 2.0, 1.0, np.where(z < -2.0, -1.0, 0.0))
    return np.where(np.isfinite(z), hold(ev, 3), np.nan), z


@ind("oiz", "options", "Strike open-interest Z-score", "{:+.1f}")
def _oiz(T):
    """the strike whose open interest grew most unusually in 15 minutes: at a put = +1 (writers under the market),
    at a call = -1. Same assumption as the change-in-OI reading."""
    out = np.full(T.n, np.nan)
    val = np.full(T.n, np.nan)
    M, sg = T.oim, T.oisg
    if M is None or sg is None or not len(M):
        return out, pd.Series(val)
    M = np.asarray(M, float)
    nb = len(M)
    d = np.full_like(M, np.nan)
    d[15:] = M[15:] - M[:-15]
    for b in range(45, nb):
        hist = d[15:b]                                   # this strike's own earlier 15-minute changes today
        okc = np.isfinite(hist).sum(axis=0) >= 10
        if not okc.any():
            continue
        mu, s = np.full(M.shape[1], np.nan), np.full(M.shape[1], np.nan)
        mu[okc], s[okc] = np.nanmean(hist[:, okc], axis=0), np.nanstd(hist[:, okc], axis=0)
        with np.errstate(all="ignore"):
            z = (d[b] - mu) / np.where(s > 0, s, np.nan)
        if np.isfinite(z).any():
            j = int(np.nanargmax(z))
            val[T.d0 + b] = z[j] * (1.0 if sg[j] > 0 else -1.0)
            out[T.d0 + b] = (1.0 if sg[j] > 0 else -1.0) if z[j] > 2.5 else 0.0
    return out, pd.Series(val)


@ind("basis", "options", "Futures-spot basis", "{:+.1f} points against its half-hour average")
def _basis(T):
    b = T.c - T.spot
    d = b - sma(b, 30).shift(1)
    return st(d > 2.0, d < -2.0, d), d


@ind("optbook", "options", "Option order books (calls against puts)", "{:+.2f}")
def _optbook(T):
    d = ema(T.cebp - T.pebp, 3)
    return st(d > 0.1, d < -0.1, d), d


# ------------------------------------------------------------------------------------------------- quantitative
@ind("kalman", "quant", "Kalman trend filter", "velocity {:+.2f} a bar")
def _kalman(T):
    c = T.c.ffill().to_numpy(float)
    a = T.atr(14).to_numpy(float)
    vel = np.full(T.n, np.nan)
    sig = np.full(T.n, np.nan)
    x = np.zeros(2)
    P = np.eye(2) * 1e3
    F = np.array([[1.0, 1.0], [0.0, 1.0]])
    started = False
    for i in range(T.n):
        if c[i] != c[i]:
            continue
        r = (a[i] if a[i] == a[i] and a[i] > 0 else 5.0) ** 2
        Q = np.array([[r * 0.01, 0.0], [0.0, r * 0.0025]])
        if not started:
            x[:] = (c[i], 0.0)
            started = True
        x = F @ x
        P = F @ P @ F.T + Q
        k = P[:, 0] / (P[0, 0] + r)
        x = x + k * (c[i] - x[0])
        P = P - np.outer(k, P[0])
        vel[i], sig[i] = x[1], math.sqrt(max(P[1, 1], 1e-12))
    t = vel / sig
    return st(t > 1.0, t < -1.0, t), pd.Series(vel)


@ind("regslope", "quant", "Regression slope 20", "{:+.2f} a bar")
def _rs(T):
    sl = slope(T.c, 20)
    t = sl * 20.0 / sd(T.c, 20).replace(0.0, np.nan)
    return st(t > 2.0, t < -2.0, t), sl


@ind("regacc", "quant", "Regression acceleration", "{:+.3f}")
def _ra(T):
    sl = slope(T.c, 10)
    acc = sl - sl.shift(10)
    z = 0.15 * T.atr(14)
    return st((acc > z) & (sl > 0), (acc < -z) & (sl < 0), acc), acc


@ind("zscore", "quant", "Z-score of price 50", "{:+.1f}")
def _z(T):
    z = (T.c - sma(T.c, 50)) / sd(T.c, 50).replace(0.0, np.nan)
    return st(z > 1.0, z < -1.0, z), z


@ind("hurst", "quant", "Hurst exponent", "{:.2f}")
def _hurst(T):
    """from how the spread of n-bar moves grows with n (1, 2, 4, 8, 16) over 120 bars: above 0.55 = trending (takes
    the direction of the move), below = sideways."""
    lc = np.log(T.c)
    lags = (1, 2, 4, 8, 16)
    v = [np.log(sd(lc.diff(k), 120).replace(0.0, np.nan)) for k in lags]
    x = np.log(np.array(lags, float))
    xm = x - x.mean()
    hst = sum(v[i] * xm[i] for i in range(len(lags))) / float((xm * xm).sum())
    d = T.dirn(15)
    return st((hst > 0.55) & (d > 0), (hst > 0.55) & (d < 0), hst), hst


@ind("entropy", "quant", "Entropy of the up/down sequence", "{:.2f} of the maximum")
def _entropy(T):
    u = (T.c.diff() > 0).astype(float).where(T.c.diff().notna())
    p = u.rolling(30, min_periods=30).mean()
    pair = (u * 2 + u.shift(1))
    hsum = 0.0
    for k in range(4):
        q = (pair == k).astype(float).where(pair.notna()).rolling(30, min_periods=30).mean()
        hsum = hsum - (q * np.log2(q.where(q > 0, 1.0)))
    e = hsum / 2.0
    return st((e < 0.9) & (p > 0.58), (e < 0.9) & (p < 0.42), e), e


@ind("fourier", "quant", "Fourier dominant cycle", "{:+.2f} a bar")
def _fourier(T):
    """the three slowest waves of the last 64 detrended bars, added back to the trend line: is the fitted curve
    rising or falling at its last bar. Recomputed every bar from that bar's own 64."""
    c = T.c.ffill().to_numpy(float)
    n = 64
    out = np.full(T.n, np.nan)
    t = np.arange(n, dtype=float)
    for i in range(n - 1, T.n):
        w = c[i - n + 1:i + 1]
        if not np.isfinite(w).all():
            continue
        b, a0 = np.polyfit(t, w, 1)
        f = np.fft.rfft(w - (a0 + b * t))
        f[4:] = 0.0
        r = np.fft.irfft(f, n)
        out[i] = b + (r[-1] - r[-2])
    out = pd.Series(out)
    z = 0.05 * T.atr(14)
    return st(out > z, out < -z, out), out


@ind("wavelet", "quant", "Wavelet trend (Haar, three scales)", "{:+.0f} of 3 scales")
def _wavelet(T):
    s = sum(np.sign((sma(T.c, n) - sma(T.c, n).shift(n)).where(lambda x: x.abs() > 0.1 * T.atr(14), 0.0)) for n in (4, 8, 16))
    return st(s >= 3, s <= -3, sma(T.c, 16).shift(16)), s


@ind("cusum", "quant", "CUSUM change detector", "{:+.1f}")
def _cusum(T):
    r = T.c.diff()
    s = sd(r, 60).shift(1)
    z = (r / s.replace(0.0, np.nan)).to_numpy(float)
    ev = np.zeros(T.n)
    val = np.zeros(T.n)
    gp = gn = 0.0
    for i in range(T.n):
        if z[i] != z[i]:
            continue
        gp, gn = max(0.0, gp + z[i] - 0.5), max(0.0, gn - z[i] - 0.5)
        val[i] = gp - gn
        if gp > 4.0:
            ev[i], gp, gn = 1.0, 0.0, 0.0
        elif gn > 4.0:
            ev[i], gp, gn = -1.0, 0.0, 0.0
    return np.where(np.isfinite(s), hold(ev, 15), np.nan), pd.Series(val)


@ind("bocpd", "quant", "Bayesian change point", "chance of a fresh regime {:.0%}")
def _bocpd(T):
    """online change-point detection on one-minute moves (known-variance normal, hazard 1/60, run lengths up to 120):
    when the chance that the current regime is under 6 bars old passes one half, the reading takes the sign of the
    new regime's mean for 10 bars."""
    r = T.c.diff()
    s = sd(r, 60).shift(1)
    x = (r / s.replace(0.0, np.nan)).to_numpy(float)
    R = 120
    Hz = 1.0 / 60.0
    p = np.zeros(R)
    p[0] = 1.0
    mu = np.zeros(R)
    kap = np.full(R, 0.5)
    ev = np.zeros(T.n)
    val = np.full(T.n, np.nan)
    was = False
    for i in range(T.n):
        if x[i] != x[i]:
            continue
        var = 1.0 + 1.0 / kap
        pred = np.exp(-0.5 * (x[i] - mu) ** 2 / var) / np.sqrt(2 * math.pi * var)
        grow = p * pred * (1 - Hz)
        cp = float((p * pred * Hz).sum())
        p = np.concatenate(([cp], grow[:-1]))
        p[-1] += grow[-1]
        tot = p.sum()
        p = p / tot if tot > 0 else np.eye(1, R, 0)[0]
        mu_n = (kap * mu + x[i]) / (kap + 1.0)
        mu = np.concatenate(([0.0], mu_n[:-1]))
        kap = np.concatenate(([0.5], (kap + 1.0)[:-1]))
        fresh = float(p[:6].sum())
        val[i] = fresh
        now = fresh > 0.5 and i > 70
        if now and not was:
            m = float((p[:6] * mu[:6]).sum())
            ev[i] = 1.0 if m > 0.1 else (-1.0 if m < -0.1 else 0.0)
        was = now
    return np.where(np.isfinite(val), hold(ev, 10), np.nan), pd.Series(val)


@ind("hmm", "quant", "Hidden Markov regime (up, flat, down)", "up {:.0%}")
def _hmm(T):
    """a three-state filter on one-minute moves in units of their own spread: drifts +0.35, 0, -0.35, states sticky
    (0.95). The reading is the state whose chance passes 0.6."""
    r = T.c.diff()
    x = (r / sd(r, 60).shift(1).replace(0.0, np.nan)).to_numpy(float)
    mu = np.array([0.35, 0.0, -0.35])
    A = np.full((3, 3), 0.025)
    np.fill_diagonal(A, 0.95)
    p = np.array([0.2, 0.6, 0.2])
    up, dn = np.full(T.n, np.nan), np.full(T.n, np.nan)
    for i in range(T.n):
        if x[i] != x[i]:
            continue
        p = (A.T @ p) * np.exp(-0.5 * (max(-6.0, min(6.0, x[i])) - mu) ** 2)
        p = p / p.sum()
        up[i], dn[i] = p[0], p[2]
    return st(up > 0.6, dn > 0.6, up), pd.Series(up)


@ind("hawkes", "quant", "Hawkes intensity of jumps", "up less down {:+.2f}")
def _hawkes(T):
    r = T.c.diff()
    a = T.atr(14).shift(1)
    u, d = (r > 0.8 * a).astype(float), (r < -0.8 * a).astype(float)
    lu, ld = u.ewm(alpha=0.15, adjust=False).mean(), d.ewm(alpha=0.15, adjust=False).mean()
    x = lu - ld
    return st((lu > 0.12) & (lu > 2 * ld), (ld > 0.12) & (ld > 2 * lu), a), x


@ind("varratio", "quant", "Variance ratio", "{:.2f}")
def _vratio(T):
    lc = np.log(T.c)
    v = (sd(lc.diff(5), 100) ** 2) / (5.0 * sd(lc.diff(), 100) ** 2).replace(0.0, np.nan)
    d = T.dirn(10)
    return st((v > 1.15) & (d > 0), (v > 1.15) & (d < 0), v), v


@ind("ou", "quant", "Mean reversion (Ornstein-Uhlenbeck)", "{:+.1f} deviations from the mean")
def _ou(T):
    """when the last 60 bars pull back to their mean (lag-1 autocorrelation of the deviation under 0.9) and price is
    more than 1.5 deviations away, the reading expects the way back: stretched up = bearish."""
    m = sma(T.c, 60)
    x = T.c - m
    phi = x.rolling(60, min_periods=60).corr(x.shift(1))
    z = x / sd(T.c, 60).replace(0.0, np.nan)
    return st((phi < 0.9) & (z < -1.5), (phi < 0.9) & (z > 1.5), phi), z


@ind("jerk", "quant", "Jerk (third derivative)", "{:+.3f}")
def _jerk(T):
    s = ema(T.c, 5)
    v = s.diff()
    j = v.diff().diff()
    z = 0.05 * T.atr(14)
    return st((j > z) & (v > 0), (j < -z) & (v < 0), j), j


@ind("xcorr", "quant", "Cross-correlation lead (Bank Nifty, heavyweights)", "leader {:+.1f} points ahead")
def _xcorr(T):
    """the intermarket catch-up reading: what Bank Nifty and the heavyweight basket did over five minutes, in Nifty
    points, less what the future did."""
    f = T.c.diff(5)
    lead = pd.concat([(T.c * np.log(T.bnf).diff(5)) * 0.45, T.hw.diff(5)], axis=1).mean(axis=1, skipna=True)
    g = lead - f
    z = 0.6 * T.atr(14) + 2.0
    return st(g > z, g < -z, g), g


@ind("transfer", "quant", "Transfer entropy (heavyweights to the future)", "{:+.3f} bits net")
def _te(T):
    """binary transfer entropy over 120 bars: does the basket's last move tell more about the future's next move
    than the other way round. When it does, the reading takes the basket's last 3-bar direction."""
    x = (T.c.diff() > 0).astype(float).where(T.c.diff().notna())
    y = (T.hw.diff() > 0).astype(float).where(T.hw.diff().notna())

    def te(src, dst):
        nxt, cur, s = dst, dst.shift(1), src.shift(1)
        tot = 0.0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    e = ((nxt == a) & (cur == b) & (s == c)).astype(float).where(nxt.notna() & cur.notna() & s.notna())
                    pj = e.rolling(120, min_periods=120).mean()
                    pbc = ((cur == b) & (s == c)).astype(float).where(cur.notna() & s.notna()).rolling(120, min_periods=120).mean()
                    pab = ((nxt == a) & (cur == b)).astype(float).where(nxt.notna() & cur.notna()).rolling(120, min_periods=120).mean()
                    pb = (cur == b).astype(float).where(cur.notna()).rolling(120, min_periods=120).mean()
                    with np.errstate(all="ignore"):
                        term = pj * np.log2((pj * pb) / (pbc * pab))
                    tot = tot + term.where(pj > 0, 0.0)
        return tot
    net = te(y, x) - te(x, y)
    d = np.sign(T.hw.diff(3)).fillna(0.0)
    return st((net > 0.01) & (d > 0), (net > 0.01) & (d < 0), net), net


@ind("mahal", "quant", "Mahalanobis distance (move, volume, delta)", "{:.1f}")
def _mahal(T):
    X = pd.concat([T.c.diff(5), np.log(T.v.replace(0.0, np.nan)), T.dv / T.v.replace(0.0, np.nan)], axis=1)
    mu = X.rolling(120, min_periods=120).mean().shift(1)
    sg = X.rolling(120, min_periods=120).std().shift(1).replace(0.0, np.nan)
    z = ((X - mu) / sg)
    # the three are only loosely related minute to minute: distance on the standardised axes
    d = np.sqrt((z ** 2).sum(axis=1, skipna=False))
    m = np.sign(T.c.diff(5)).fillna(0.0)
    return st((d > 3.0) & (m > 0), (d > 3.0) & (m < 0), d), d


@ind("sprt", "quant", "Sequential test of the drift (SPRT)", "{:+.1f}")
def _sprt(T):
    """Wald's test on one-minute moves in units of their spread: drift +0.2 against -0.2, 5 % error each way. A
    decision is kept until the test, restarted, decides the other way or 30 bars pass."""
    r = T.c.diff()
    x = (r / sd(r, 60).shift(1).replace(0.0, np.nan)).to_numpy(float)
    bound = math.log(0.95 / 0.05)
    ev = np.zeros(T.n)
    val = np.zeros(T.n)
    llr = 0.0
    for i in range(T.n):
        if x[i] != x[i]:
            continue
        llr += 0.4 * max(-4.0, min(4.0, x[i]))
        val[i] = llr
        if llr > bound:
            ev[i], llr = 1.0, 0.0
        elif llr < -bound:
            ev[i], llr = -1.0, 0.0
    return np.where(np.isfinite(x), hold(ev, 30), np.nan), pd.Series(val)


@ind("rvratio", "quant", "Realized volatility ratio", "{:.2f}")
def _rvr(T):
    r2 = np.log(T.c).diff() ** 2
    q = np.sqrt(sma(r2, 5) / sma(r2, 30).replace(0.0, np.nan))
    d = T.dirn(5)
    return st((q > 1.5) & (d > 0), (q > 1.5) & (d < 0), q), q


# ------------------------------------------------------------------------------------------------- running it
IDS = [r[0] for r in REG]
META = {r[0]: dict(cat=r[1], name=r[2], fmt=r[3]) for r in REG}


def compute(T, only=None):
    """{id: (state array, value array)} for every indicator; one that raises gives all-NaN (never takes the rest down)."""
    out = {}
    for iid, cat, name, fmt, f in REG:
        if only and iid not in only:
            continue
        try:
            s, v = f(T)
            s = np.asarray(s, float)
            v = np.asarray(v, float)
            if len(s) != T.n or len(v) != T.n:
                raise ValueError("length")
        except Exception:
            s, v = np.full(T.n, np.nan), np.full(T.n, np.nan)
        out[iid] = (s, v)
    return out


def counts(states):
    """(bullish, bearish, sideways, not ready) over a list of readings."""
    a = np.asarray(states, float)
    return int((a > 0).sum()), int((a < 0).sum()), int((a == 0).sum()), int((~np.isfinite(a)).sum())


# ------------------------------------------------------------------------------------------------- the minute table
SEC_COLS = ("px", "cv", "bq", "aq")
OPT_COLS = ("cep", "pep", "cpx", "ppx", "dadj", "strd", "ceoi", "peoi", "iv", "ivc", "ivp", "gex", "brd", "syn",
            "cebp", "pebp", "spot", "bnf", "hw", "fin")


def minute_bar(px, cv, bq, aq, b, prev_sign=0.0):
    """one minute's bar from the 1 Hz arrays: seconds b*60 .. b*60+59. Returns a dict and the last tick sign.
    Signed volume by the tick rule: a second's volume counts as bought if the mid rose, sold if it fell, and takes
    the last sign if the mid did not move."""
    a, e = b * 60, b * 60 + 60
    p = px[a:e]
    ok = np.isfinite(p)
    if not ok.any():
        return None, prev_sign
    first, last = int(np.argmax(ok)), int(len(p) - 1 - np.argmax(ok[::-1]))
    base = cv[a - 1] if a > 0 and np.isfinite(cv[a - 1]) else np.nan
    c = cv[a:e]
    cfull = np.concatenate(([base], c))
    cf = pd.Series(cfull).ffill().to_numpy()
    dvol = np.clip(np.diff(cf), 0.0, None)
    dvol = np.where(np.isfinite(dvol), dvol, 0.0)
    pp = np.concatenate(([px[a - 1] if a > 0 else np.nan], p))
    pf = pd.Series(pp).ffill().to_numpy()
    d = np.sign(np.diff(pf))
    d = np.where(np.isfinite(d), d, 0.0)
    sg = np.zeros(len(d))
    s = prev_sign
    for i in range(len(d)):
        if d[i] != 0:
            s = d[i]
        sg[i] = s
    vol = float(dvol.sum())
    k = int(np.argmax(dvol)) if vol > 0 else 0
    with np.errstate(all="ignore"):
        row = dict(o=float(p[first]), h=float(np.nanmax(p)), l=float(np.nanmin(p)), c=float(p[last]), v=vol,
                   dv=float((dvol * sg).sum()), act=float((dvol > 0).sum()),
                   bq=float(np.nanmean(bq[a:e])) if np.isfinite(bq[a:e]).any() else np.nan,
                   aq=float(np.nanmean(aq[a:e])) if np.isfinite(aq[a:e]).any() else np.nan,
                   burst=float(dvol[k]) if vol > 0 else np.nan, bdir=float(sg[k]))
    return row, s


def option_row(L, i0, i1, state):
    """the option-chain sums for one minute from a council LiveDay: rows i0 (end of the minute before) and i1 (end of
    this minute). `state` carries the running indices (premium indices are sums of changes on a strike set fixed
    within the minute, so they do not jump when the money moves to the next strike)."""
    out = {k: np.nan for k in OPT_COLS}
    F = L.fut[i1] if np.isfinite(L.fut[i1]) else L.fwd[i1]
    out["spot"], out["bnf"], out["syn"] = float(L.spot[i1]), float(L.bnf[i1]), float(L.fwd[i1])
    out["fin"] = float(L.fin[i1]) if getattr(L, "fin", None) is not None else np.nan
    if getattr(L, "hwl", None) is not None and i0 >= 0:
        with np.errstate(all="ignore"):
            d = (L.hwl[i1].astype(float) - L.hwl[i0].astype(float))
            w = np.asarray(L.hww, float)[:len(d)]
            ok = np.isfinite(d)
            if ok.any() and np.isfinite(F):
                state["hw"] = state.get("hw", 0.0) + float(F * (d[ok] * w[ok]).sum() / w[ok].sum())
        out["hw"] = state.get("hw", np.nan)
    nc = len(L.K)
    if not nc or not np.isfinite(F):
        return out, None, None
    K = np.asarray(L.K, float)
    ce = np.asarray(L.rr) == "CE"
    pe = ~ce
    near, wide = np.abs(K - F) <= NEAR, np.abs(K - F) <= WIDE
    mid1 = L.mid[i1, :nc].astype(float)
    mid0 = L.mid[i0, :nc].astype(float) if i0 >= 0 else np.full(nc, np.nan)
    dm = mid1 - mid0
    with np.errstate(all="ignore"):
        def mean(mask, a):
            x = a[mask]
            x = x[np.isfinite(x)]
            return float(x.mean()) if len(x) else np.nan

        def total(mask, a):
            x = a[mask]
            x = x[np.isfinite(x)]
            return float(x.sum()) if len(x) else np.nan
        dce, dpe = mean(ce & near, dm), mean(pe & near, dm)
        for k, d in (("cep", dce), ("pep", dpe)):
            if d == d:
                state[k] = state.get(k, 0.0) + d
            out[k] = state.get(k, np.nan)
        out["cpx"], out["ppx"] = mean(ce & near, mid1), mean(pe & near, mid1)
        dl = L.delta[i1, :nc].astype(float)
        dF = (L.fut[i1] - L.fut[i0]) if i0 >= 0 else np.nan
        dc, dp = mean(ce & near, np.abs(dl)), mean(pe & near, np.abs(dl))
        if dce == dce and dpe == dpe and dF == dF and dc == dc and dp == dp:
            out["dadj"] = (dce - dpe) - (dc + dp) * dF
        up_c, up_p = (dm > 0) & ce & wide, (dm > 0) & pe & wide
        nfin = int((np.isfinite(dm) & wide).sum())
        out["brd"] = (int(up_c.sum()) - int(up_p.sum())) / (nfin / 2.0) if nfin >= 6 else np.nan
        # the straddle at the strike nearest the future, as a chain-rolled index
        ks = np.unique(K)
        k0 = float(ks[np.argmin(np.abs(ks - F))])
        ic, ip = L.col.get((int(k0), "CE")), L.col.get((int(k0), "PE"))
        if ic is not None and ip is not None:
            if dm[ic] == dm[ic] and dm[ip] == dm[ip]:
                state["strd"] = state.get("strd", 0.0) + float(dm[ic] + dm[ip])
            out["strd"] = state.get("strd", np.nan)
            iv = L.iv[i1, :nc].astype(float)
            out["iv"] = float(np.nanmean([iv[ic], iv[ip]])) if (iv[ic] == iv[ic] or iv[ip] == iv[ip]) else np.nan
            jc, jp = L.col.get((int(k0 + 150), "CE")), L.col.get((int(k0 - 150), "PE"))
            out["ivc"] = float(iv[jc]) if jc is not None else np.nan
            out["ivp"] = float(iv[jp]) if jp is not None else np.nan
        oi = L.oi[i1, :nc].astype(float)
        out["ceoi"], out["peoi"] = total(ce & wide, oi), total(pe & wide, oi)
        gm = L.gamma[i1, :nc].astype(float) * oi
        gc, gp = total(ce & wide, gm), total(pe & wide, gm)
        if gc == gc and gp == gp and (gc + gp) > 0:
            out["gex"] = (gc - gp) / (gc + gp)
        tb, ts = L.tbq[i1, :nc].astype(float), L.tsq[i1, :nc].astype(float)
        for k, m in (("cebp", ce & near), ("pebp", pe & near)):
            b_, s_ = total(m, tb), total(m, ts)
            out[k] = (b_ - s_) / (b_ + s_) if (b_ == b_ and s_ == s_ and b_ + s_ > 0) else np.nan
    return out, np.where(wide, oi, np.nan), np.where(ce, -1.0, 1.0)


def prior_levels(prior):
    """levels of the earlier sessions [(day, h, l, c, v) ...], oldest first: the previous day's high, low, close and
    the five-session high and low."""
    if not prior:
        return {}
    d = prior[-1]
    with np.errstate(all="ignore"):
        out = dict(pdh=float(np.nanmax(d[1])), pdl=float(np.nanmin(d[2])), pwh=float(np.nanmax([np.nanmax(p[1]) for p in prior])),
                   pwl=float(np.nanmin([np.nanmin(p[2]) for p in prior])))
        c = d[3][np.isfinite(d[3])]
        out["pdc"] = float(c[-1]) if len(c) else np.nan
    return out


class Book:
    """Today's minute table, built once a minute; the same class is driven by the engine (second by second) and by
    the research tool (a whole recorded day at once)."""

    def __init__(self, day, prior=None, capacity=NB):
        self.day = str(day)
        self.prior = list(prior or [])                 # [(day, h, l, c, v)] oldest first
        self.capacity = int(capacity)
        n = self.capacity * 60 + 1
        self.sec = {k: np.full(n, np.nan) for k in SEC_COLS}
        self.rows = [None] * self.capacity              # per finished minute: the bar dict (with option sums)
        self.oim = [None] * self.capacity
        self.oisg = None
        self.nb = 0                                     # finished minutes
        self._sign = 0.0
        self._ost = {}
        self._vw = np.full(self.capacity, np.nan)

    def second(self, i, px, cv, bq, aq):
        if 0 <= i < len(self.sec["px"]):
            self.sec["px"][i], self.sec["cv"][i], self.sec["bq"][i], self.sec["aq"][i] = px, cv, bq, aq

    def close(self, b, L=None, vw=None, i0=None, i1=None):
        """finish minute b (its 60 seconds are in). L = the council LiveDay for the option sums, read at row i1 (the
        minute's last second unless the caller knows the newest row written is earlier) against row i0."""
        if not (0 <= b < self.capacity):
            return
        row, self._sign = minute_bar(self.sec["px"], self.sec["cv"], self.sec["bq"], self.sec["aq"], b, self._sign)
        if row is None:
            row = {}
        if L is not None:
            try:
                i1 = b * 60 + 59 if i1 is None else i1
                o, oi, sg = option_row(L, b * 60 - 1 if i0 is None else i0, i1, self._ost)
                row.update(o)
                if oi is not None:
                    self.oim[b] = oi
                    self.oisg = sg
            except Exception:
                pass
        if vw is not None and vw == vw and vw > 0:
            row["vw"] = float(vw)
        self.rows[b] = row
        self.nb = max(self.nb, b + 1)

    def cols(self, nb=None):
        """the raw columns for bars 0..nb-1 of today with WARM_DAYS earlier sessions in front: (columns, row where
        today starts, levels of the earlier sessions, the side of each open-interest column). Plain numpy, so the
        engine can hand it to the worker process without touching pandas."""
        nb = self.nb if nb is None else nb
        if not 0 <= nb <= self.capacity:
            raise ValueError("Indicator minute outside session buffer")
        pri = self.prior[-WARM_DAYS:]
        keys = ("o", "h", "l", "c", "v", "dv", "act", "bq", "aq", "burst", "bdir", "vw") + OPT_COLS
        cols = {k: [] for k in keys}
        day, tb = [], []
        d0 = 0
        for di, p in enumerate(pri):
            # AVWAP reserves space through 15:45. Padding is not elapsed time.
            # Keep gaps inside a day and any real later closes, and use exactly
            # the same span for prices, option placeholders and minute labels.
            price = dict(zip(("h", "l", "c", "v"), p[1:5], strict=True))
            span = len(price["c"])
            if any(len(a) != span for a in price.values()):
                raise ValueError(f"Inconsistent prior indicator bars for {p[0]}")
            if span > NB:
                extra = np.flatnonzero(np.isfinite(price["c"][NB:]))
                span = NB + (int(extra[-1]) + 1 if extra.size else 0)
            # The placeholders are never changed. Each output column gets an
            # independent allocation below, including for an empty session.
            missing = np.full(span, np.nan)
            for k in keys:
                cols[k].append(price[k][:span] if k in price else missing)
            day.append(np.full(span, di))
            tb.append(np.arange(span))
            d0 += span
        rows = [self.rows[b] or {} for b in range(nb)]
        nan = np.nan
        for k in keys:
            cols[k].append(np.array([row.get(k, nan) for row in rows], float))
        day.append(np.full(nb, len(pri)))
        tb.append(np.arange(nb))
        C = {k: np.concatenate(v) for k, v in cols.items()}
        C["day"], C["tb"] = np.concatenate(day).astype(float), np.concatenate(tb).astype(float)
        width = max((len(x) for x in self.oim[:nb] if x is not None), default=0)
        if width:
            M = np.full((nb, width), np.nan)
            for b in range(nb):
                x = self.oim[b]
                if x is not None:
                    M[b, :len(x)] = x
            C["oim"] = M
        P = prior_levels(self.prior)
        # anchors of the five-day AVWAPs that lie inside the table (earlier sessions in the table only)
        if d0 > 0:
            h, l = C["h"][:d0], C["l"][:d0]
            if np.isfinite(h).any():
                P["hi_at"], P["lo_at"] = int(np.nanargmax(h)), int(np.nanargmin(l))
        return C, d0, P, self.oisg

    def table(self, nb=None):
        return make_table(*self.cols(nb))


def make_table(C, d0, P, oisg):
    T = Table(C, d0, P)
    T.oisg = oisg
    return T


def panel_rows(T, R):
    """the panel's rows for the newest bar: [{id, s, v, since}], `since` = the bar of today at which the present
    reading began (None if it has held since the open)."""
    rows = []
    for iid in IDS:
        s, v = R[iid]
        cur = s[-1] if len(s) else np.nan
        today = s[T.d0:]
        since = None
        if len(today) and cur == cur:
            j = len(today) - 1
            while j > 0 and today[j - 1] == cur:
                j -= 1
            since = j if j > 0 else None
        rows.append(dict(id=iid, s=None if cur != cur else int(cur), v=None if not len(v) or v[-1] != v[-1] else float(v[-1]),
                         since=since))
    return rows


def read(book, nb=None):
    T = book.table(nb)
    R = compute(T)
    return panel_rows(T, R), R, T
