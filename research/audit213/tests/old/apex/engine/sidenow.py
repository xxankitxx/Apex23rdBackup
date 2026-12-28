"""Which side now (2 Dec 2026 evening). Display only: nothing here is read by any decision.

Owner: "even if I decide to enter at any given point in time, the system should very well let me know which side
to enter."

Four readings of the forward, each CALL, PUT or neither, every second. All four were written before any result:
  band    the forward is outside the noise-area band of this minute (the noise_brk book's band)
  range   the forward is outside the high / low of the first 45 minutes (from 10:00)
  move    the forward has moved 20 points or more over the last 20 minutes
  avg     the forward is 10 points or more from its average of the day so far
The side is where at least two more readings point one way than the other; otherwise there is no clear side.

It is where the books' own ingredients lean, not a forecast. The card prints the COUNTED record of buying that side
with the same number of readings agreeing (research/conductor/side_now.py -> data/learning/side_now.json), whatever
that record says.

    read(i, fwd, band)   rows <= i only
    record(...)          the cached counted record"""
import json
import os

import numpy as np

from .. import config

PATH = os.path.join(config.LEARN_DIR, "side_now.json")
ORB_S = 2700            # the first 45 minutes
MOVE_S, MOVE_PTS = 1200, 20.0
AVG_MIN_S, AVG_PTS = 300, 10.0
BAND_FIRST, BAND_LAST = 5, 344
NAMES = {"band": "Usual range for this time of day", "range": "First 45 minutes' range",
         "move": "Last 20 minutes", "avg": "Against today's average"}
_cache = {"path": None, "mtime": None, "rec": None}


def _last(fwd, i):
    """the last finite forward in rows i-5 .. i"""
    for k in range(i, max(-1, i - 6), -1):
        if np.isfinite(fwd[k]):
            return float(fwd[k])
    return None


def read(i, fwd, band=None, memo=None):
    """{"score": -4..4, "side": "CE"|"PE"|None, "readings": [{"key", "name", "dir", "text"}]} at row i, or None when
    there is no forward. band: noise_brk.band_for(day)[0] or None. memo: a dict kept by the caller for the day (the
    opening range and the day's open are found once)."""
    if i < 0 or i >= len(fwd):
        return None
    f = _last(fwd, i)
    if f is None:
        return None
    memo = {} if memo is None else memo
    out = []

    def add(key, d, text):
        out.append({"key": key, "name": NAMES[key], "dir": int(d), "text": text})

    if memo.get("open") is None:
        w = np.flatnonzero(np.isfinite(fwd[:i + 1]))
        memo["open"] = float(fwd[w[0]]) if len(w) else None
    f0 = memo.get("open")
    m = i // 60
    if band is not None and f0 and m >= BAND_FIRST:
        w = float(band["prof"][min(m, BAND_LAST)]); pc = float(band["pc"])
        up, dn = max(f0, pc) * (1.0 + w), min(f0, pc) * (1.0 - w)
        d = 1 if f > up else -1 if f < dn else 0
        add("band", d, f"{f:,.0f} is {'above' if d > 0 else 'below' if d < 0 else 'inside'} {dn:,.0f} to {up:,.0f}")
    else:
        add("band", 0, "no band for today" if band is None else "from 09:20")
    if i >= ORB_S:
        if memo.get("orb") is None:
            seg = fwd[:ORB_S]
            seg = seg[np.isfinite(seg)]
            memo["orb"] = (float(seg.max()), float(seg.min())) if len(seg) else (None, None)
        hi, lo = memo["orb"]
        if hi is None:
            add("range", 0, "no prices in the first 45 minutes")
        else:
            d = 1 if f > hi else -1 if f < lo else 0
            add("range", d, f"{f:,.0f} is {'above' if d > 0 else 'below' if d < 0 else 'inside'} {lo:,.0f} to {hi:,.0f}")
    else:
        add("range", 0, "forming until 10:00")
    if i >= MOVE_S and np.isfinite(fwd[i - MOVE_S]):
        mv = f - float(fwd[i - MOVE_S])
        add("move", 1 if mv >= MOVE_PTS else -1 if mv <= -MOVE_PTS else 0, f"{mv:+.0f} points (20 needed)")
    else:
        add("move", 0, "from 09:35")
    if i >= AVG_MIN_S:
        seg = fwd[:i + 1]
        av = float(np.nanmean(seg)) if np.isfinite(seg).any() else None
        if av is None:
            add("avg", 0, "no average yet")
        else:
            df = f - av
            add("avg", 1 if df >= AVG_PTS else -1 if df <= -AVG_PTS else 0, f"{df:+.0f} points from {av:,.0f} (10 needed)")
    else:
        add("avg", 0, "from 09:20")
    score = sum(r["dir"] for r in out)
    return {"score": score, "side": "CE" if score >= 2 else "PE" if score <= -2 else None, "readings": out}


def load(path=None):
    path = PATH if path is None else path
    try:
        mt = os.path.getmtime(path)
    except OSError:
        return None
    if _cache["path"] != path or _cache["mtime"] != mt:
        try:
            with open(path, encoding="utf-8") as fh:
                _cache.update(path=path, mtime=mt, rec=json.load(fh))
        except (OSError, ValueError):
            _cache.update(path=path, mtime=mt, rec=None)
    return _cache["rec"]


def record(score, expiry, rec=None):
    """the counted record for this many readings agreeing, on this kind of day: {"n", "won", "mean", "days", "to",
    "base_won", "base_mean"} or None."""
    try:
        rec = load() if rec is None else rec
        g = ((rec or {}).get("expiry" if expiry else "normal") or {})
        c = g.get(str(min(abs(int(score)), 4)))
        if not c or c.get("n", 0) < 20:
            return None
        b = g.get("any") or {}
        return {"n": c["n"], "won_pct": round(100.0 * c["won"] / c["n"]), "mean": round(c["sum"] / c["n"], 1),
                "days": rec.get("n_days"), "to": rec.get("to"),
                "base_won_pct": round(100.0 * b["won"] / b["n"]) if b.get("n") else None,
                "base_mean": round(b["sum"] / b["n"], 1) if b.get("n") else None}
    except Exception:
        return None
