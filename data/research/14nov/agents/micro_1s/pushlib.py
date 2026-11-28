"""micro_1s push-count exhaustion fade (normal days only).

A 'push' = the smoothed future (fs, 5-s EMA) makes a NEW 60-second high (the second it first exceeds every second of
the previous 60 s; a run of new-high seconds counts once). Over the last 15 minutes, count up-pushes minus down-pushes.
When the net count is at least K (a grinding move made of many small fresh highs, i.e. buyers pressing again and
again) buy the PUT at the next minute end; at most -K buy the CALL. Read once per minute (i = 60 m + 59), first minute
of each stretch, at most one signal per side per 15 minutes; the champion's normal-day ladder.
DELAY seconds are added to the signal (the fill comes DELAY + 1 s later) so the entry does not sit on the
future's own last-trade print (see the fill-timing note in the results)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import mlib


def make(K=27, W=900, gap=900, delay=0, expiry=False, ladder=None):
    def signals(ctx):
        D = ctx["D"]
        if D["dte0"] and not expiry:
            return []
        em = ctx["meta"]["em"] or np.nan
        X = mlib.micro_feats(D, em)
        net = X[f"nh{W}"] - X[f"nl{W}"]
        out = []
        last = {"CE": -10 ** 9, "PE": -10 ** 9}
        prev = {"CE": False, "PE": False}
        for m in range(5, 345):
            i = 60 * m + 59
            st = {"PE": bool(net[i] >= K), "CE": bool(net[i] <= -K)}
            for side in ("CE", "PE"):
                if st[side] and not prev[side] and i - last[side] >= gap:
                    out.append((i + delay, side, f"push{K}") if ladder is None else (i + delay, side, f"push{K}", ladder))
                    last[side] = i
                prev[side] = st[side]
        return out
    return signals
