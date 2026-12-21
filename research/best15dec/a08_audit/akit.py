"""a08 audit kit: fast day runs with a cache. Read-only."""
import os, sys, time, json, pickle
os.environ.setdefault("APEX_PORT", "9008")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
import bkit as BK
K, R = BK.K, BK.R
DAYS = list(K.DAYS); LIVE = list(K.LIVE); LOT = K.LOT; START = K.START
FOUR = BK.CONDUCTORS["four"]

def walk(by, days, rate=0.0, cap_limit=None):
    a, rows, per = K._walk(by, days, rate, cap_limit)
    return a

def mywalk(trades, rate=0.0, cap_limit=None, start=START):
    """independent money walk over [(entry, exit)]: all the money, whole lots of 65."""
    cap = float(start); n = lost = 0; peak = cap; dd = 0.0
    for e, x in trades:
        lots = int(cap // (e * LOT * (1 + rate)))
        if cap_limit is not None: lots = min(lots, int(cap_limit // (e * LOT)))
        if lots < 1: continue
        q = lots * LOT; pnl = q * (x - e) - rate * q * (e + x); cap += pnl; n += 1; lost += pnl <= 0
        peak = max(peak, cap); dd = min(dd, cap / peak - 1)
    return round(cap), n, lost, round(100 * dd, 1)

def ex(by, days=None):
    return [(float(t["entry"]), float(t["exit"])) for d in (days or DAYS) for t in by.get(d) or []]
