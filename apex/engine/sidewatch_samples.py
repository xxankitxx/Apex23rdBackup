"""Optional, display-only Side Watch evidence. Runs in its existing once-a-minute worker.

Council rows are second samples and can carry prior observations. They do not
certify exchange OHLC. Reject holes, blackouts, stale quotes and missing volume
rather than claiming a completed one-sided sample from a partial observation.
"""
import numpy as np


def _clock(end):
    minutes = 555 + end // 60
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _valid(D, rows, j):
    age = D.age[rows, j]
    return (D.fwd_fresh[rows] & (age >= 0) & (age <= 5)
            & np.isfinite(D.ltp[rows, j]) & (D.ltp[rows, j] > 0)
            & np.isfinite(D.avg[rows, j]) & (D.avg[rows, j] > 0)
            & np.isfinite(D.ttq[rows, j]) & (D.ttq[rows, j] > 0))


def _bar(D, j, prev, end, seconds):
    if end < seconds:
        return None
    rows = slice(end - seconds, end)
    if not _valid(D, rows, j).all():
        return None
    avg, qty, _ = prev
    q = D.ttq[rows, j].astype(float)
    if q[-1] <= q[0] or (np.diff(q) < 0).any():
        return None
    px = D.ltp[rows, j]
    line = (avg * qty + D.avg[rows, j] * q) / (qty + q)
    gap = px - line
    # Compare before rounding. A moving line can cross the wick even if
    # the whole sampled bar ends up under its final value.
    return dict(t=_clock(end), high=round(float(px.max()), 2), line=round(float(line[-1]), 2),
                close=round(float(px[-1]), 2), below=bool(px.max() < line[-1]),
                stayed_below=bool(gap.max() < 0), stayed_above=bool(gap.min() > 0),
                bounce=bool(gap[0] > 0 >= gap.min() and gap[-1] > 0 and px[-1] > px[0]))


def _pivots(D, j, end):
    """One prominent high and low from at most 45 complete minutes. Use
    cumulative turnover immediately before the pivot minute as the origin."""
    n = min(45, end // 60)
    if n < 5:
        return []
    start = end - n * 60
    rows = slice(start, end)
    good = _valid(D, rows, j).reshape(n, 60).all(axis=1)
    # Restrict to contiguous, observed history after a gap.
    if not good.all():
        start += 60 * (int(np.flatnonzero(~good)[-1]) + 1)
        n = (end - start) // 60
    if n < 5:
        return []
    q = D.ttq[start:end, j].astype(float)
    if (np.diff(q) < 0).any():
        return []
    px = D.ltp[start:end, j].reshape(n, 60)
    hi, lo = px.max(axis=1), px.min(axis=1)
    scale = max(.05, float(np.median(hi - lo)))
    q1 = q[59::60]
    # First minute cannot be a pivot, so the missing initial quantity is immaterial.
    vol = np.diff(q1, prepend=q1[0])
    base = max(1., float(np.median(vol[1:])))
    out = []
    for title, values in (("high", hi), ("low", -lo)):
        rank, best = 0., None
        for k in range(2, n - 2):
            margin = float(values[k] - max(values[k-2], values[k-1], values[k+1], values[k+2]))
            if margin <= 0 or vol[k] <= 0:
                continue
            move = float(hi[k] - min(lo[k+1:k+3]) if title == "high" else max(hi[k+1:k+3]) - lo[k])
            score = (margin + move) / scale * (1 + min(2., vol[k] / base) / 4) / (1 + (n - k - 3) / 15)
            previous=values[max(0,k-12):k-2]
            broke=bool(len(previous) and (values[k]>previous).all())
            score *= 1.25 if broke else 1.0
            if score > rank:
                best, rank = k, score
                extra = dict(rank=round(float(rank),3), broke=broke, prominence=round(margin,2),
                             departure=round(move,2))
        if best is None:
            continue
        t = start + best * 60
        q0 = q1[best-1]
        turnover = D.avg[end-1, j] * q[-1] - D.avg[t-1, j] * q0
        if turnover > 0 and q[-1] > q0:
            out.append(dict(kind=title, t=_clock(t), known=_clock(t + 180),
                            line=round(float(turnover / (q[-1] - q0)), 2), **extra))
    return out


def evidence(watch, D, i, call, put):
    """Read completed minutes only. The two anchors and wings share one expiry."""
    end = (i + 1) // 60 * 60
    if (end <= 0 or end > 22500 or not D.fwd_fresh[end - 1]
            or D.day != watch.day or D.expiry != watch.expiry):
        return None
    last = end - 1
    fwd = float(D.fwd[last])
    if not np.isfinite(fwd) or fwd <= 0:
        return None

    def quote(key):
        j = D.col.get(key)
        prev = watch.prev.get(key)
        if (j is None or not prev or not _valid(D, last, j)
                or not 0 < D.ttq[last - 59, j] < D.ttq[last, j]
                or not all(np.isfinite(x) and x > 0 for x in prev[:2])):
            return None
        return dict(strike=key[0], side=key[1], px=round(float(D.ltp[last, j]), 2),
                    line=round(float(watch.line(D, last, key)), 2), today=round(float(D.avg[last, j]), 2))

    # A five-minute bar is eligible only after its following minute has closed.
    five = (end - 60) // 300 * 300
    prior = (five - 300) // 900 * 900
    latest = end // 900 * 900
    result = dict(t=_clock(end), near=[])
    if np.isfinite(D.fvw[last]) and D.fvw[last] > 0 and np.isfinite(D.fut[last]) and D.fut[last] > 0:
        result["future"] = dict(mid=round(float(D.fut[last]), 2), today=round(float(D.fvw[last]), 2))
    atm = int(np.floor(fwd / 50 + .5)) * 50
    for leg in (call, put):
        rr = leg["side"]
        key = (leg["strike"], rr)
        pair = result[rr] = quote(key)
        if pair:
            j, prev = D.col[key], watch.prev[key]
            pair.update(latest=_bar(D, j, prev, latest, 900),
                        five=_bar(D, j, prev, five, 300), one=_bar(D, j, prev, five + 60, 60) if five else None,
                        pivots=_pivots(D, j, end))
            pair["prior"] = pair["latest"] if latest == prior else _bar(D, j, prev, prior, 900)
        for step in (-1, 0, 1, 2):
            wing = quote((atm + step * (50 if rr == "PE" else -50), rr))
            if wing:
                result["near"].append(wing)
    return result
