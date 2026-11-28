"""feats: the photograph's price-only trend items recomputed from a per-second price array, so that the same
yes/no conditions can be asked of sessions that have no photograph (the broker's 1-second futures history).

trend_feats(P, i, d, V=None) -> dict
    P  per-second price 09:15:00 .. 15:30:00 (NaN before the first print, forward-filled after)
    i  the second of the trigger (rows > i are never read)
    d  +1 for a call, -1 for a put
    V  cumulative traded volume per second (for the VWAP items), or None
Definitions follow apex/engine/weather.py, weather4.py, regime.py, daystate.py, impulse.py. Every item uses rows <= i.
"""
import numpy as np

PB_W = 2700


def ffill(a):
    """forward-fill the holes of a per-second array (rows before the first print stay NaN)."""
    a = np.asarray(a, dtype=float)
    idx = np.where(np.isfinite(a), np.arange(len(a)), 0)
    np.maximum.accumulate(idx, out=idx)
    f = a[idx]
    f[~np.maximum.accumulate(np.isfinite(a))] = np.nan
    return f


def _marks(P, i, i0, n, step=60):
    """P at i, i-step, ... (n+1 marks), or None if any lies before the first print."""
    if i - n * step < i0:
        return None
    return P[i - n * step:i + 1:step][::-1]            # newest first


def trend_feats(P, i, d, V=None):
    out = {}
    ok = np.isfinite(P[:i + 1])
    if not ok.any():
        return out
    i0 = int(np.argmax(ok))
    sp = float(P[i])
    seg = P[i0:i + 1]
    out["mins_open"] = i / 60.0
    # efficiency
    n = (i - i0) // 60
    if n >= 15:
        m = P[i - n * 60:i + 1:60]
        path = float(np.abs(np.diff(m)).sum())
        out["er_day"] = abs(m[-1] - m[0]) / path if path > 0 else np.nan
    for name, nm in (("60", 60), ("30", 30)):
        m = _marks(P, i, i0, nm)
        if m is not None:
            path = float(np.abs(np.diff(m)).sum())
            if path > 0:
                net = m[0] - m[-1]
                out["er" + name] = abs(net) / path
                if name == "60":
                    out["dir60"] = float(np.sign(net) * d)
    m = _marks(P, i, i0, 60)
    if m is not None:
        df = -np.diff(m)                                 # m[k-1] - m[k], newest first
        sg = np.sign(df[df != 0])
        out["reversals60"] = float((sg[1:] != sg[:-1]).sum())
    # the day's range
    hi, lo = float(seg.max()), float(seg.min())
    if hi > lo:
        pr = (sp - lo) / (hi - lo)
        out["pos_in_range"] = pr
        out["pos_dir"] = pr if d > 0 else 1.0 - pr
        t_hi, t_lo = int(np.argmax(seg)), int(np.argmin(seg))
        out["give"] = (hi - sp) / (hi - lo) if t_hi > t_lo else (sp - lo) / (hi - lo)
        out["day_move_share"] = (sp - float(seg[0])) * d / (hi - lo)
        out["range_now"] = hi - lo
    out["day_move"] = (sp - float(seg[0])) * d
    # 1-minute marks, newest first, as many as exist (max 61)
    nk = min(60, (i - i0) // 60)
    m = P[i - nk * 60:i + 1:60][::-1]
    n_ok = len(m)
    df = m[:-1] - m[1:]
    if len(df) >= 30:
        out["with_share30"] = float(((df[:30] > 0) if d > 0 else (df[:30] < 0)).mean())
    if len(df) >= 14:
        g, l = df[:14][df[:14] > 0].sum(), -df[:14][df[:14] < 0].sum()
        if g + l > 0:
            v = 100.0 * g / (g + l)
            out["rsi14_1m"] = v if d > 0 else 100.0 - v
    if n_ok >= 20:
        sd = float(np.std(m[:20]))
        if sd > 0:
            out["z20"] = (sp - float(np.mean(m[:20]))) / sd * d
    mas = {k: float(np.mean(m[:k])) for k in (5, 20, 60) if n_ok >= k}
    if len(mas) == 3:
        out["ma_stack"] = float(sum(1 for v in mas.values() if (sp - v) * d > 0))
    if n_ok >= 25:
        out["ma20_slope"] = (float(np.mean(m[:20])) - float(np.mean(m[5:25]))) * d
    # five-minute structure: higher highs and higher lows over the last six 5-min windows
    if i - 1800 >= i0:
        hl = [(float(P[i - 300 * (j + 1) + 1:i - 300 * j + 1].max()), float(P[i - 300 * (j + 1) + 1:i - 300 * j + 1].min())) for j in range(6)]
        up = sum(1 for j in range(5) if hl[j][0] > hl[j + 1][0] and hl[j][1] > hl[j + 1][1])
        dn = sum(1 for j in range(5) if hl[j][0] < hl[j + 1][0] and hl[j][1] < hl[j + 1][1])
        out["hh_hl5"] = float(up if d > 0 else dn)
    # the regime module's own inputs (futures): 5-min efficiency on 15-s samples, its direction, the old range
    if i - 300 >= i0:
        p5 = P[i - 300:i + 1:15]
        path5 = float(np.abs(np.diff(p5)).sum())
        mv5 = float(p5[-1] - p5[0])
        out["er5"] = abs(mv5) / path5 if path5 > 0 else 0.0
        out["regime_with"] = float(np.sign(mv5) == d) if mv5 != 0 else np.nan
        out["mv300"] = mv5 * d
    if i - 60 >= i0:
        p1 = P[i - 60:i + 1:5]
        path1 = float(np.abs(np.diff(p1)).sum())
        out["er1"] = abs(float(p1[-1] - p1[0])) / path1 if path1 > 0 else 0.0
    a, b = i - 2100, i - 300
    if b - max(a, i0) >= 900:
        old = P[max(a, i0):b + 1]
        out["regime_broke_with"] = float((1 if sp > old.max() else -1 if sp < old.min() else 0) * d)
    # the 45-minute impulse window (the pullback book's own): direction, depth of the pullback, age of the extreme
    w0 = max(i0, i - PB_W)
    win = P[w0:i + 1]
    if len(win) > 60:
        k_hi, k_lo = int(np.argmax(win)), int(np.argmin(win))
        rng = float(win.max() - win.min())
        if rng > 0 and k_hi != k_lo:
            dd = 1 if k_hi > k_lo else -1
            ext = max(k_hi, k_lo)
            out["imp_with"] = float(dd == d)
            out["imp_age_min"] = (len(win) - 1 - ext) / 60.0
            out["imp_depth"] = (float(win.max()) - sp) / rng if dd > 0 else (sp - float(win.min())) / rng
            out["imp_rng"] = rng
    # VWAP items (cumulative volume needed)
    if V is not None:
        v = V[i0:i + 1]
        dv = np.diff(v, prepend=v[0])
        dv = np.where(np.isfinite(dv) & (dv > 0), dv, 0.0)
        cv = np.cumsum(dv)
        pv = np.cumsum(seg * dv)
        with np.errstate(all="ignore"):
            vw = np.where(cv > 0, pv / cv, np.nan)
        ext = seg - vw
        e = ext[np.isfinite(ext)]
        if len(e) >= 60 and np.isfinite(ext[-1]):
            x = float(ext[-1])
            out["vwap_ext"] = x * d
            out["vwap_side_with"] = float(x * d > 0) if x != 0 else np.nan
            sd = float(np.std(e))
            out["vwap_z"] = x / sd * d if sd > 0 else np.nan
            sg = np.sign(e[e != 0])
            out["vwap_cross_n"] = float((sg[1:] != sg[:-1]).sum()) if len(sg) > 1 else 0.0
            out["regime_ext_pct"] = float(100.0 * np.mean(np.abs(e[:-1]) <= abs(x))) if len(e) > 60 else np.nan
    return out
