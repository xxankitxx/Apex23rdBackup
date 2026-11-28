"""micro_1s screen 1 (found only, minute grid, exact arena labels): families A-G of one-second microstructure."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import sim, arena
T = sim.grid()
REC = "--rec" in sys.argv
V = []


def go(name, ce, pe, lad="def", gap=900, level=False):
    Tr = sim.run(T, ce, pe, lad=lad, gap=gap, level=level)
    R = sim.score(T, Tr, name=f"{name}|{lad}")
    if REC:
        arena.record("micro_1s", f"{name}|{lad}", R, "scr1 grid screen (found, minute grid, ml_gbm labels)")
    V.append(name)
    return R


c = T
with np.errstate(invalid="ignore"):
    print("idea days trades per_day winners per_trade day_sum t days_up worst h1 h2 pooled_gain")
    # A: push-count exhaustion
    for W in (300, 900):
        for k in ((10, 13, 16) if W == 300 else (18, 24, 30)):
            s = c[f"nhl{W}"]
            for lad in ("def", "short"):
                go(f"A_pushfade_W{W}_k{k}", s <= -k, s >= k, lad)
                go(f"A_pushfollow_W{W}_k{k}", s >= k, s <= -k, lad)
    # B: local-vol velocity burst
    for L in (60, 300):
        for z in ((0.8, 1.0, 1.2) if L == 60 else (0.6, 0.8, 1.0)):
            s = c[f"zl{L}"]
            for lad in ("def", "short"):
                go(f"B_burstfollow_L{L}_z{z}", s >= z, s <= -z, lad)
                go(f"B_burstfade_L{L}_z{z}", s <= -z, s >= z, lad)
    # C: climax = stretched 20-min move and a same-direction 60-s burst -> fade
    for zm in (0.4, 0.6):
        for zb in (0.6, 0.9):
            for lad in ("def", "short"):
                go(f"C_climaxfade_m{zm}_b{zb}", (c.m20 <= -zm) & (c.zl60 <= -zb), (c.m20 >= zm) & (c.zl60 >= zb), lad)
    # D: deceleration after a stretched move -> fade when the 60-s velocity turns against it
    for zm in (0.4, 0.6):
        for vv in (3.0, 6.0):
            for lad in ("def", "short"):
                go(f"D_turnfade_m{zm}_v{vv}", (c.m20 <= -zm) & (c.v60 >= vv), (c.m20 >= zm) & (c.v60 <= -vv), lad)
    # E: realised-vol jump, follow / fade the 60-s move
    for r in (1.8, 2.5):
        for lad in ("def", "short"):
            go(f"E_rvjump_follow_r{r}", (c.rvr >= r) & (c.v60 > 0), (c.rvr >= r) & (c.v60 < 0), lad)
            go(f"E_rvjump_fade_r{r}", (c.rvr >= r) & (c.v60 < 0), (c.rvr >= r) & (c.v60 > 0), lad)
    # F: variance-ratio regime
    for lad in ("def", "short"):
        go("F_vr_lo_fade300", (c.vr30 < 0.8) & (c.ze300 <= -1.5), (c.vr30 < 0.8) & (c.ze300 >= 1.5), lad)
        go("F_vr_hi_follow300", (c.vr30 > 1.4) & (c.ze300 >= 1.5), (c.vr30 > 1.4) & (c.ze300 <= -1.5), lad)
    # G: minute-bar runs
    for k in (4, 6):
        for lad in ("def", "short"):
            go(f"G_barrun_fade_k{k}", c.bars_dn >= k, c.bars_up >= k, lad)
            go(f"G_barrun_follow_k{k}", c.bars_up >= k, c.bars_dn >= k, lad)
print("variants", len(V))
