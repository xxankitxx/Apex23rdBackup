"""shared plumbing for the oi_flow generators: minute features from the captured option chain (oi_lib) joined with
the per-second price arrays read at each decision second 60*m+59. Every value is known by that second."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import oi_lib


def frame(ctx):
    O = oi_lib.feats(ctx)
    if O is None:
        return None
    X = ctx["X"]; em = ctx["meta"]["em"]
    if not em:
        return None
    i = O.i.to_numpy()
    for k in ("mom300", "mom900", "mom1200", "mom1800", "mom3600"):
        O["x_" + k + "_z"] = X[k][i] / em
    for c in ("cwd", "pwd", "mpd"):
        O[c + "_z"] = O[c] / em
    O["em"] = em
    return O


def edges(on, gap_min):
    """first minute of each run of `on`, at least gap_min minutes after the previous firing."""
    on = np.asarray(on, bool)
    out = []; last = -10 ** 9
    prev = False
    for n, v in enumerate(on):
        if v and not prev and n - last >= gap_min:
            out.append(n); last = n
        prev = v
    return out
