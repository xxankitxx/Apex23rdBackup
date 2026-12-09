"""6 Dec (owner's two documents on setups: "implement all ten setups as independent event detectors rather than ten
standalone strategies").

Each detector marks the one-minute bar at which a named setup completes, with its direction (+1 = a call setup,
-1 = a put setup). A detector is NOT a trading rule: it takes no trade. What followed each kind of event on the
recorded sessions is counted by research/indicators/study.py and printed beside it on the screen.

Same table and same rules of the file as apex/engine/indicators.py: causal, one-minute bars of the future.
"""
import numpy as np
import pandas as pd

from . import indicators as I
from .indicators import ema, sma, hh, ll, sd

REG = []                      # (id, name, what it is, function)


def det(sid, name, what):
    def deco(f):
        REG.append((sid, name, what, f))
        return f
    return deco


def _first(mask, T, per_day=True):
    """only the first True of each session."""
    m = pd.Series(np.asarray(mask, bool))
    return (m & (m.groupby(T.day).cumsum() == 1)).to_numpy()


def _ev(up, dn):
    return np.where(np.asarray(up, bool), 1.0, np.where(np.asarray(dn, bool), -1.0, 0.0))


def _cross_up(a, b):
    a, b = I.S(a), I.S(b)
    return (a > b) & (a.shift(1) <= b.shift(1))


@det("sweep_mss", "Liquidity sweep, then structure shift",
     "a swing low is taken out and price closes back above it, then within 10 bars closes above the last minor swing high (mirror for puts)")
def _sweep_mss(T):
    ev, _ = I.sweep_events(T)
    sh, sl = I._swings(T, 2)
    up, dn = np.full(T.n, np.nan), np.full(T.n, np.nan)
    for i, _, p in sh:
        up[i] = p
    for i, _, p in sl:
        dn[i] = p
    up, dn = pd.Series(up).ffill().to_numpy(), pd.Series(dn).ffill().to_numpy()
    c = T.c.to_numpy(float)
    out = np.zeros(T.n)
    side, left, lvl = 0.0, 0, np.nan
    for i in range(T.n):
        if ev[i] != 0:
            side, left = ev[i], 10
            lvl = up[i] if side > 0 else dn[i]
        elif left > 0:
            left -= 1
            if lvl == lvl and ((side > 0 and c[i] > lvl) or (side < 0 and c[i] < lvl)):
                out[i], left = side, 0
    return out


@det("brk_retest", "Breakout and retest",
     "a close through the 30-bar high, a pull-back to within 0.3 ATR of that level inside 15 bars, and a bar that closes up off it")
def _brk_retest(T):
    up, lo = hh(T.h, 30).shift(1).to_numpy(float), ll(T.l, 30).shift(1).to_numpy(float)
    o, h, l, c, a = (x.to_numpy(float) for x in (T.o, T.h, T.l, T.c, T.atr(14)))
    out = np.zeros(T.n)
    side, lvl, left, away = 0.0, np.nan, 0, False
    for i in range(T.n):
        if not (c[i] == c[i] and a[i] == a[i]):
            continue
        if up[i] == up[i] and c[i] > up[i] and side <= 0:
            side, lvl, left, away = 1.0, up[i], 15, False
            continue
        if lo[i] == lo[i] and c[i] < lo[i] and side >= 0:
            side, lvl, left, away = -1.0, lo[i], 15, False
            continue
        if left > 0:
            left -= 1
            if side > 0:
                if c[i] < lvl - 0.5 * a[i]:
                    side, left = 0.0, 0
                elif l[i] <= lvl + 0.3 * a[i] and c[i] > lvl and c[i] > o[i]:
                    out[i], side, left = 1.0, 0.0, 0
            elif side < 0:
                if c[i] > lvl + 0.5 * a[i]:
                    side, left = 0.0, 0
                elif h[i] >= lvl - 0.3 * a[i] and c[i] < lvl and c[i] < o[i]:
                    out[i], side, left = -1.0, 0.0, 0
            if left == 0:
                side = 0.0
    return out


def _reclaim(T, line, need=10):
    """two closes beyond a line after `need` or more bars on the other side."""
    line = I.S(line)
    above = (T.c > line).astype(float).where(np.isfinite(line))
    below_run = (1 - above).rolling(need, min_periods=need).sum().shift(2)
    above_run = above.rolling(need, min_periods=need).sum().shift(2)
    two_up = (above == 1) & (above.shift(1) == 1)
    two_dn = (above == 0) & (above.shift(1) == 0)
    return _ev(two_up & (below_run >= need - 1), two_dn & (above_run >= need - 1))


@det("vwap_reclaim", "VWAP reclaim / rejection",
     "two closes back above the session VWAP after ten bars under it (mirror: two closes back under it)")
def _vwap_reclaim(T):
    return np.where(T.tb >= 15, _reclaim(T, T.vwap), 0.0)


@det("avwap_reclaim", "Anchored VWAP reclaim / rejection",
     "the same, at the anchored VWAP from the five-session high (for calls) and from the five-session low (for puts)")
def _avwap_reclaim(T):
    st_, _ = I._avwap5(T)
    s = pd.Series(st_)
    return _ev((s == 1) & (s.shift(1) != 1) & (s.shift(2) != 1), (s == -1) & (s.shift(1) != -1) & (s.shift(2) != -1))


@det("absorb", "Order-flow absorption",
     "heavy selling by the tick rule on 1.5 times the usual volume and the bar does not close lower (mirror for puts)")
def _absorb(T):
    return I.absorb_events(T)


@det("exhaust", "Order-flow exhaustion",
     "a new 20-bar low on shrinking volume and shrinking selling (mirror: a new high on shrinking buying)")
def _exhaust(T):
    return I.exhaust_events(T)


@det("squeeze_brk", "Squeeze breakout",
     "Bollinger bands inside the Keltner channel for six bars or more, then a close outside the Bollinger band")
def _squeeze(T):
    mid, s = I._bb(T)
    a = T.atr(20)
    on = ((mid + 2 * s < ema(T.c, 20) + 1.5 * a) & (mid - 2 * s > ema(T.c, 20) - 1.5 * a)).astype(float)
    was = on.rolling(6, min_periods=6).sum().shift(1) >= 6
    recent = was.astype(float).rolling(3, min_periods=1).max() > 0
    e = pd.Series(_ev(recent & (T.c > mid + 2 * s), recent & (T.c < mid - 2 * s)))
    return e.where(e != e.shift(1), 0.0).to_numpy()


@det("trend_pb", "Trend pullback and re-acceleration",
     "EMA 20 above EMA 50 with ADX 20 or more, a dip to the EMA 20 in the last five bars, then a close above the prior bar's high on more than usual volume")
def _trend_pb(T):
    e20, e50 = ema(T.c, 20), ema(T.c, 50)
    _, _, adx = I._dmi(T)
    a = T.atr(14)
    vol = T.v > sma(T.v, 20).shift(1)
    dip = ((T.l <= e20 + 0.2 * a).astype(float).rolling(5, min_periods=1).max().shift(1) > 0)
    pop = ((T.h >= e20 - 0.2 * a).astype(float).rolling(5, min_periods=1).max().shift(1) > 0)
    up = (e20 > e50) & (adx >= 20) & dip & (T.c > T.h.shift(1)) & vol & (T.c > e20)
    dn = (e20 < e50) & (adx >= 20) & pop & (T.c < T.l.shift(1)) & vol & (T.c < e20)
    return _ev(up, dn)


@det("fvg_ret", "Fair value gap after displacement",
     "a three-bar gap left by a bar with a body over 1.5 ATR; price comes back into the gap within 20 bars and closes up out of it")
def _fvg_ret(T):
    o, h, l, c, a = (x.to_numpy(float) for x in (T.o, T.h, T.l, T.c, T.atr(14)))
    out = np.zeros(T.n)
    z, left = None, 0
    for i in range(3, T.n):
        if not (c[i] == c[i] and a[i] == a[i] and a[i] > 0):
            continue
        if z is not None:
            left -= 1
            sg, lo, hi = z
            if sg > 0:
                if c[i] < lo:
                    z = None
                elif l[i] <= hi and c[i] > hi and c[i] > o[i]:
                    out[i], z = 1.0, None
            else:
                if c[i] > hi:
                    z = None
                elif h[i] >= lo and c[i] < lo and c[i] < o[i]:
                    out[i], z = -1.0, None
            if z is not None and left <= 0:
                z = None
        j = i - 1                                               # the gap's middle bar is the displacement bar
        body = c[j] - o[j]
        if l[i] > h[i - 2] and body > 1.5 * a[j]:
            z, left = (1.0, h[i - 2], l[i]), 20
        elif h[i] < l[i - 2] and -body > 1.5 * a[j]:
            z, left = (-1.0, h[i], l[i - 2]), 20
    return out


@det("orb15", "Opening range breakout",
     "the first close outside the first 15 minutes' range, each side once a day")
def _orb(T):
    first = T.tb < 15
    hi = T.h.where(first).groupby(T.day).transform("max").where(~first)
    lo = T.l.where(first).groupby(T.day).transform("min").where(~first)
    return _ev(_first(T.c > hi, T), _first(T.c < lo, T))


@det("wyckoff", "Wyckoff spring / upthrust",
     "inside a range (30 bars under 6 ATR wide) a bar pierces the range low and closes back in, in the upper half of the bar, on more than usual volume")
def _wyckoff(T):
    up, lo = hh(T.h, 30).shift(1), ll(T.l, 30).shift(1)
    a = T.atr(14)
    rng = (up - lo) < 6 * a
    vol = T.v > sma(T.v, 20).shift(1)
    pos = (T.c - T.l) / (T.h - T.l).replace(0.0, np.nan)
    return _ev(rng & vol & (T.l < lo) & (T.c > lo) & (pos > 0.5), rng & vol & (T.h > up) & (T.c < up) & (pos < 0.5))


@det("catchup", "Intermarket catch-up",
     "Bank Nifty and the heavyweight basket have moved further in five minutes than the Nifty future (in Nifty points)")
def _catchup(T):
    s, _ = I._xcorr(T)
    s = pd.Series(s)
    return _ev((s == 1) & (s.shift(1) != 1), (s == -1) & (s.shift(1) != -1))


@det("ema_x_vwap", "EMA 9 / 21 cross on the right side of VWAP",
     "EMA 9 crosses above EMA 21 while price is above the session VWAP (mirror below it)")
def _ema_x(T):
    e9, e21 = ema(T.c, 9), ema(T.c, 21)
    return _ev(_cross_up(e9, e21) & (T.c > T.vwap), _cross_up(e21, e9) & (T.c < T.vwap))


@det("fib_pb", "Fibonacci 50-61.8 % pullback",
     "after a leg of 4 ATR or more between confirmed swings, price is 50 to 61.8 % of the way back and prints a bar that closes up (mirror for puts)")
def _fib_pb(T):
    sh, sl = I._swings(T, 3)
    o, c, a = T.o.to_numpy(float), T.c.to_numpy(float), T.atr(14).to_numpy(float)
    evs = sorted([(i, j, p, 1) for i, j, p in sh] + [(i, j, p, -1) for i, j, p in sl])
    out = np.zeros(T.n)
    k = 0
    last_hi = last_lo = None
    leg = None                # (side, start price, end price, valid until bar)
    for i in range(T.n):
        while k < len(evs) and evs[k][0] <= i:
            _, j, p, kind = evs[k]
            if kind > 0:
                last_hi = (j, p)
                if last_lo and j > last_lo[0] and a[i] == a[i] and p - last_lo[1] >= 4 * a[i]:
                    leg = (1.0, last_lo[1], p, i + 30)
            else:
                last_lo = (j, p)
                if last_hi and j > last_hi[0] and a[i] == a[i] and last_hi[1] - p >= 4 * a[i]:
                    leg = (-1.0, last_hi[1], p, i + 30)
            k += 1
        if leg is None or c[i] != c[i]:
            continue
        sg, p0, p1, until = leg
        if i > until:
            leg = None
            continue
        back = (p1 - c[i]) / (p1 - p0)
        if back > 0.8:
            leg = None
        elif 0.5 <= back <= 0.66 and ((sg > 0 and c[i] > o[i] and c[i] > c[i - 1]) or (sg < 0 and c[i] < o[i] and c[i] < c[i - 1])):
            out[i], leg = sg, None
    return out


@det("trendline", "Trendline break with volume",
     "a close through the line drawn through the last two confirmed swing highs (a falling line) on 1.3 times the usual volume (mirror through rising lows)")
def _trendline(T):
    sh, sl = I._swings(T, 3)
    c = T.c.to_numpy(float)
    vol = (T.v > 1.3 * sma(T.v, 20).shift(1)).to_numpy(bool)
    out = np.zeros(T.n)
    for arr, sg in ((sh, 1.0), (sl, -1.0)):
        k = 0
        line = None
        for i in range(T.n):
            while k + 1 < len(arr) and arr[k + 1][0] <= i:
                a_, b_ = arr[k], arr[k + 1]
                k += 1
                sl_ = (b_[2] - a_[2]) / max(1, b_[1] - a_[1])
                line = (b_[1], b_[2], sl_, i + 40) if ((sg > 0 and sl_ < 0) or (sg < 0 and sl_ > 0)) else None
            if line is None or c[i] != c[i]:
                continue
            if i > line[3]:
                line = None
                continue
            y = line[1] + line[2] * (i - line[0])
            if vol[i] and ((sg > 0 and c[i] > y and c[i - 1] <= line[1] + line[2] * (i - 1 - line[0])) or
                           (sg < 0 and c[i] < y and c[i - 1] >= line[1] + line[2] * (i - 1 - line[0]))):
                out[i], line = sg, None
    return out


@det("pinbar", "Hammer / pin bar",
     "a bar at a 20-bar low whose lower wick is twice its body or more and which closes in its top third (mirror: shooting star at a 20-bar high)")
def _pin(T):
    body = (T.c - T.o).abs()
    rg = (T.h - T.l).replace(0.0, np.nan)
    lw, uw = np.minimum(T.o, T.c) - T.l, T.h - np.maximum(T.o, T.c)
    pos = (T.c - T.l) / rg
    big = rg > 0.8 * T.atr(14)
    return _ev(big & (T.l <= ll(T.l, 20)) & (lw >= 2 * body) & (pos > 0.66), big & (T.h >= hh(T.h, 20)) & (uw >= 2 * body) & (pos < 0.34))


@det("engulf", "Engulfing bar at a 20-bar extreme",
     "an up bar whose body covers the previous down bar's body, within 0.5 ATR of the 20-bar low (mirror at the high)")
def _engulf(T):
    a = T.atr(14)
    po, pc = T.o.shift(1), T.c.shift(1)
    up = (pc < po) & (T.c > T.o) & (T.c >= po) & (T.o <= pc) & ((T.c - T.o) > 0.5 * a) & (np.minimum(T.l, T.l.shift(1)) <= ll(T.l, 20) + 0.5 * a)
    dn = (pc > po) & (T.c < T.o) & (T.c <= po) & (T.o >= pc) & ((T.o - T.c) > 0.5 * a) & (np.maximum(T.h, T.h.shift(1)) >= hh(T.h, 20) - 0.5 * a)
    return _ev(up, dn)


@det("sweep_reclaim", "Sweep and reclaim",
     "a bar trades through the last confirmed swing low and closes back above it (mirror at a swing high)")
def _sweep_reclaim(T):
    return I.sweep_events(T)[0]


@det("flag", "Flag",
     "a five-bar push of 3 ATR or more, four to ten bars that give back under half of it in a tight range, then a close through the range in the push's direction")
def _flag(T):
    h, l, c, a = (x.to_numpy(float) for x in (T.h, T.l, T.c, T.atr(14)))
    out = np.zeros(T.n)
    pole = None               # (side, bar, size, base price)
    for i in range(6, T.n):
        if not (c[i] == c[i] and a[i] == a[i] and c[i - 5] == c[i - 5]):
            continue
        mv = c[i] - c[i - 5]
        if abs(mv) >= 3 * a[i] and (pole is None or abs(mv) > pole[2] or i - pole[1] > 10):
            pole = (1.0 if mv > 0 else -1.0, i, abs(mv), c[i])
            continue
        if pole is None:
            continue
        sg, at, size, top = pole
        n = i - at
        if n > 11:
            pole = None
            continue
        if n >= 5:
            wh, wl = np.nanmax(h[at + 1:i]), np.nanmin(l[at + 1:i])
            tight = (wh - wl) < 0.5 * size
            held = (top - wl) < 0.5 * size if sg > 0 else (wh - top) < 0.5 * size
            if tight and held and ((sg > 0 and c[i] > wh) or (sg < 0 and c[i] < wl)):
                out[i], pole = sg, None
    return out


@det("double", "Double bottom / double top",
     "two confirmed swing lows within 0.3 ATR of each other, 10 to 60 bars apart, then a close above the high between them (mirror for a double top)")
def _double(T):
    sh, sl = I._swings(T, 3)
    h, l, c, a = (x.to_numpy(float) for x in (T.h, T.l, T.c, T.atr(14)))
    out = np.zeros(T.n)
    for arr, sg in ((sl, 1.0), (sh, -1.0)):
        k = 0
        pat = None            # (neckline, valid until)
        for i in range(T.n):
            while k + 1 < len(arr) and arr[k + 1][0] <= i:
                p, q = arr[k], arr[k + 1]
                k += 1
                if 10 <= q[1] - p[1] <= 60 and a[i] == a[i] and abs(q[2] - p[2]) <= 0.3 * a[i]:
                    neck = np.nanmax(h[p[1]:q[1] + 1]) if sg > 0 else np.nanmin(l[p[1]:q[1] + 1])
                    pat = (neck, i + 20)
            if pat is None or c[i] != c[i]:
                continue
            if i > pat[1]:
                pat = None
            elif (sg > 0 and c[i] > pat[0]) or (sg < 0 and c[i] < pat[0]):
                out[i], pat = sg, None
    return out


IDS = [r[0] for r in REG]
META = {r[0]: dict(name=r[1], what=r[2]) for r in REG}


def compute(T):
    out = {}
    for sid, name, what, f in REG:
        try:
            e = np.nan_to_num(np.asarray(f(T), float))
            if len(e) != T.n:
                raise ValueError("length")
        except Exception:
            e = np.zeros(T.n)
        out[sid] = e
    return out
