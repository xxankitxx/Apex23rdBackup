"""a07: a second filter beside B, on the trades B + G still takes. Shared pieces. Read-only."""
import os, sys, json, math
os.environ["APEX_PORT"] = "9007"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
import bkit as BK
DAYS = list(BK.K.DAYS); FIRST, LAST = set(DAYS[:18]), set(DAYS[18:])
BOOKS = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]
NAME = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout", "all": "every book"}
NOT_READING = ("ret", "book", "day", "side", "t_in", "tod", "hold_min")
GREEKS = [k for k in next(iter(BK.FE.values())) if k not in NOT_READING]          # the 52
LAGS = (10, 30, 60, 300, 900)
REGIMES = ("DIRECTIONAL", "BREAKOUT", "UNCERTAIN", "RANGE", "CHOP")


def readings(day, book, t):
    """every reading for one candidate trade, known one second before the signal. t = the book's own trade record."""
    o = {}; sgn = 1.0 if t["rr"] == "CE" else -1.0
    f = BK.FE.get((day, book, round(float(t["t_in"]))))
    if f:
        for k in GREEKS:
            o[k] = float(f[k])
        o["delta"] = abs(o["delta"])
        for L in LAGS:                                         # the same moves, counted in the trade's own direction
            o["fut_way_%d" % L] = sgn * float(f["d_fut_%d" % L])
            o["delta_way_%d" % L] = float(f["d_delta_%d" % L]) * (1.0 if f["delta"] >= 0 else -1.0)
    s = t.get("signal_trig") or {}
    for k in ("S", "r15", "z", "sigma15", "trend30", "range5"):
        v = s.get(k)
        if v is not None:
            o["sig_" + k] = float(v)
    for k in ("r15", "z", "trend30"):
        if s.get(k) is not None:
            o["sig_%s_way" % k] = sgn * float(s[k])
    if s.get("regime_dir") is not None:
        o["sig_regime_dir_way"] = sgn * float(s["regime_dir"])
    if s.get("regime") is not None:
        for r in REGIMES:
            o["sig_regime_is_" + r] = 1.0 if s["regime"] == r else 0.0
    if t.get("delta_in") is not None:
        o["rec_delta_in"] = abs(float(t["delta_in"]))
    if t.get("spot_in") is not None:
        o["rec_spot_in"] = float(t["spot_in"])
        o["rec_in_the_money_pts"] = sgn * (float(t["spot_in"]) - float(t["strike"]))
    return {k: v for k, v in o.items() if v is not None and math.isfinite(v)}


def raw(day, book, t_in):
    for t in BK.C.load()[day]["books"].get(book, []):
        if round(float(t["t_in"])) == round(float(t_in)):
            return t
    return None


def second(book, reading, low, thr):
    """the second filter as a bkit rule: this book ('all' = every book) is refused when the reading is under (low) / over thr."""
    def rule(day, trig, m, t, closed, ctx):
        b = m["book"]
        if book != "all" and b != book:
            return None
        v = readings(day, b, t).get(reading)
        if v is not None and (v < thr if low else v > thr):
            return "2nd: %s %s %s %.4g" % (NAME.get(book, book), reading, "under" if low else "over", thr)
        return None
    return rule


def with_bg(extra):
    return BK.both(BK.bg(), extra)
