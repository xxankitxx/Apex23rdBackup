"""Market conditions for the HELD trade (3 Dec 2026 night). Display only: nothing here is read by any decision.

Owner: "when already in a trade, if market conditions go against it, it does not ... scream to the end-user that this
is a very bad trade. ... if market conditions are in favor, it does not scream that this is a very good trade."

Five readings every second, each WITH the trade, AGAINST it or neither. All written before any result, round numbers:
  hw       the heavyweight stocks, by Nifty weight, moved 5 Nifty points or more over 5 minutes
  breadth  half or more of the heavyweights' weight moved one way over 5 minutes
  bank     the Bank Nifty future moved 5 Nifty points or more over 5 minutes
  nifty    Nifty's forward moved 10 points or more over 5 minutes
  avg      the forward is 5 points or more from its average of the day so far
AGAINST = three more readings against the trade than with it; IN FAVOUR = three more with it; else MIXED.

It describes the market now. It is NOT a forecast: tested the same night on the leader's taped trades
(research/tapes3dec/intrade.py), selling or tightening on "against" lost money, because half of those trades
recovered. So the card prints the COUNTED record beside the word (research/conductor/conditions.py ->
data/learning/conditions.json): of the leader's trades that showed this reading, how many ended as losers and what
the option still did from that second to the trade's own exit.

    read(i, L, side)     L: a council LiveDay (fwd, bnf, hwl, hww); rows <= i only
    record(state)        the cached counted record"""
import json
import os

import numpy as np

from .. import config

PATH = os.path.join(config.LEARN_DIR, "conditions.json")
W = 300                                   # every move reading looks back 5 minutes
HW_PTS, BANK_PTS, NIFTY_PTS, AVG_PTS, BREADTH = 5.0, 5.0, 10.0, 5.0, 0.5
NET = 3                                   # readings one way minus the other for AGAINST / IN FAVOUR
AVG_MIN_S = 300
NAMES = {"hw": "Heavyweight stocks, 5 min", "breadth": "How many heavyweights agree", "bank": "Bank Nifty, 5 min",
         "nifty": "Nifty, 5 min", "avg": "Against today's average"}
_cache = {"path": None, "mtime": None, "rec": None}


def _at(a, i):
    """the last finite value in rows i-5 .. i, or None"""
    for k in range(i, max(-1, i - 6), -1):
        v = a[k]
        if v == v and np.isfinite(v):
            return float(v)
    return None


def read(i, L, side, memo=None):
    """{"score": -5..5, "state": "AGAINST"|"FAVOUR"|"MIXED", "readings": [{"key", "name", "dir", "text"}]} for a held
    `side` ("CE"/"PE") at row i, or None without a forward. dir is +1 with the trade, -1 against it, 0 neither.
    memo: a dict the caller keeps for the day (the running sum for the day's average)."""
    fwd = L.fwd
    if i < 0 or i >= len(fwd) or side not in ("CE", "PE"):
        return None
    f = _at(fwd, i)
    if f is None:
        return None
    d = 1 if side == "CE" else -1
    out = []

    def add(key, v, level, text):
        s = 0 if v is None else (1 if v >= level else -1 if v <= -level else 0)
        out.append({"key": key, "name": NAMES[key], "dir": int(s * d), "text": text})

    j = i - W
    hw = br = None
    hwl, hww = getattr(L, "hwl", None), getattr(L, "hww", None)
    if hwl is not None and hww is not None and j >= 0 and hwl.shape[1] == len(hww):
        dl = hwl[i].astype(float) - hwl[j].astype(float)
        ok = np.isfinite(dl) & (hww > 0)
        den = float(hww[ok].sum())
        if den >= 0.7 * float(hww[hww > 0].sum()) and den > 0:
            hw = f * float((dl[ok] * hww[ok]).sum()) / den
            br = float((np.sign(dl[ok]) * hww[ok]).sum()) / den
    add("hw", hw, HW_PTS, "no heavyweight prices" if hw is None else f"{hw:+.0f} Nifty points")
    add("breadth", br, BREADTH, "no heavyweight prices" if br is None else f"{50 * (1 + br):.0f} % of the weight is up")
    bank = None
    bnf = getattr(L, "bnf", None)
    if bnf is not None and j >= 0:
        b1, b0 = _at(bnf, i), _at(bnf, j)
        if b1 and b0 and b0 > 0:
            bank = f * float(np.log(b1 / b0))
    add("bank", bank, BANK_PTS, "no Bank Nifty price" if bank is None else f"{bank:+.0f} Nifty points")
    f0 = _at(fwd, j) if j >= 0 else None
    mv = None if f0 is None else f - f0
    add("nifty", mv, NIFTY_PTS, "too early" if mv is None else f"{mv:+.0f} points")
    memo = {} if memo is None else memo
    k0, s, n = memo.get("i", -1), memo.get("s", 0.0), memo.get("n", 0)
    if i > k0:
        seg = fwd[k0 + 1:i + 1]
        m = np.isfinite(seg)
        s, n = s + float(seg[m].sum()), n + int(m.sum())
        memo.update(i=i, s=s, n=n)
    av = (f - s / n) if n >= AVG_MIN_S else None
    add("avg", av, AVG_PTS, "too early" if av is None else f"{av:+.0f} points from the day's average")
    score = sum(r["dir"] for r in out)
    return {"score": score, "state": "FAVOUR" if score >= NET else "AGAINST" if score <= -NET else "MIXED", "readings": out}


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


def record(state, rec=None):
    """the counted record of the leader's taped trades that showed this state: {"n", "lost_pct", "after", "fell_pct",
    "all_lost_pct", "days", "to"} or None (MIXED, no file, or under 20 trades)."""
    try:
        rec = load() if rec is None else rec
        c = ((rec or {}).get("states") or {}).get(state)
        if not c or c.get("n", 0) < 20:
            return None
        return {"n": c["n"], "lost_pct": round(100.0 * c["lost"] / c["n"]), "after": round(c["after"] / c["n"], 1),
                "fell_pct": round(100.0 * c["fell"] / c["n"]), "all_lost_pct": rec.get("all_lost_pct"),
                "days": rec.get("n_days"), "to": rec.get("to")}
    except Exception:
        return None
