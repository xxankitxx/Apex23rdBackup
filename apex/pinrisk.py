"""Vajra's pin risk levels for the live panel (30 Dec 2026, owner: "Is the trade on the correct side of pin risk levels which
I calculate in the other Vajra project"). DISPLAY ONLY: read by the gateway for the page; no book and no account reads it.

Vajra writes one line a round (about four a second, flushed every round) to tapes/<date>/round_tape.jsonl: its Nifty, its
lower and its upper level. Only the last few kilobytes of that file are read here, never written, and Vajra is not asked
anything, so a slow or closed Vajra cannot slow this system, nor the other way round.

near   the level Nifty is nearer to: "upper" speaks for a CALL, "lower" for a PUT, None exactly in the middle. Beyond a
       level counts as nearest to it, as in Vajra's own alarm (orchestrator: du <= dl).
Counted on 49 recorded days: the live account lost 77 of 136 trades with this support and 39 of 68 against it, 57 % both."""
import json
import os
import threading
import time

ROOT = os.environ.get("APEX_VAJRA_DIR") or r"D:\ClaudePinRiskImproved"
FRESH_S = 10.0          # an older line is not a reading of now
KEEP_S = 0.5            # one read serves every open page
TAIL = 8192
_lock = threading.Lock()
_kept = {"t": -1e9, "v": None}


def _last(path):
    """The last whole line that reads as a round, or None. A line still being written is passed over."""
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        n = f.tell()
        f.seek(max(0, n - TAIL))
        raw = f.read()
    for line in reversed(raw.split(b"\n")):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if isinstance(r, dict) and "ts" in r:
            return r
    return None


def _num(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and 1000 < x < 1e6 else None


def read(now=None, root=None):
    now = time.time() if now is None else now
    day = time.strftime("%Y-%m-%d", time.gmtime(now + 19800))
    try:
        r = _last(os.path.join(root or ROOT, "tapes", day, "round_tape.jsonl"))
    except OSError:
        return {"ok": False, "why": "Vajra is not running today"}
    if r is None:
        return {"ok": False, "why": "Vajra has not written a round yet"}
    try:
        at = float(r["ts"]) / 1000.0
    except (TypeError, ValueError):
        return {"ok": False, "why": "Vajra's line cannot be read"}
    age = now - at
    if not -FRESH_S <= age <= FRESH_S:
        return {"ok": False, "at": at, "why": "Vajra's levels have stopped updating"}
    spot, up, lo = _num(r.get("spot")), _num(r.get("upper")), _num(r.get("lower"))
    if spot is None or up is None or lo is None or up <= lo:
        return {"ok": False, "at": at, "why": "Vajra has no levels yet"}
    du, dl = up - spot, spot - lo
    return {"ok": True, "at": at, "spot": round(spot, 2), "upper": round(up, 2), "lower": round(lo, 2),
            "to_upper": round(du, 2), "to_lower": round(dl, 2), "near": None if abs(du - dl) < 0.005 else "upper" if du < dl else "lower",
            "held": bool(r.get("levels_stale")), "health": None if r.get("health") in (None, "ok") else str(r["health"])[:80]}


def current():
    with _lock:
        t = time.monotonic()
        if t - _kept["t"] >= KEEP_S:
            try:
                _kept["v"] = read()
            except Exception:                                  # a display reading must never fail the gateway
                _kept["v"] = {"ok": False, "why": "Vajra's levels cannot be read"}
            _kept["t"] = time.monotonic()
        return _kept["v"]
