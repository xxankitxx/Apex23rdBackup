"""rule scan on the found table with sim.run (arena's own one-position rule over arena-priced labels). Found only."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import sim

T = sim.table()
for c in ("cwd", "pwd", "mpd", "x_mom300", "x_mom900", "x_mom1200", "x_mom1800", "x_mom3600"):
    T[c + "_z"] = T[c] / T.em
m = T.minute.to_numpy()


def edge(mask, gap=20):
    """first minute of each run, per day, at least gap minutes after the previous firing of that mask."""
    mask = np.asarray(mask, bool)
    out = np.zeros(len(mask), bool)
    d = T.day.to_numpy(); cur = None; last = -10 ** 9; prev = False
    for r in range(len(mask)):
        if d[r] != cur:
            cur = d[r]; last = -10 ** 9; prev = False
        if mask[r] and not prev and m[r] - last >= gap:
            out[r] = True; last = m[r]
        prev = mask[r]
    return out


def test(name, ce, pe, edge_gap=None, typ=None, **kw):
    ce = np.asarray(ce, bool) & T.y_CE.notna().to_numpy(); pe = np.asarray(pe, bool) & T.y_PE.notna().to_numpy()
    if edge_gap:
        ce, pe = edge(ce, edge_gap), edge(pe, edge_gap)
    Tr = sim.run(T, ce, pe, **kw)
    return sim.score(Tr, name=name), Tr


if __name__ == "__main__":
    pass
