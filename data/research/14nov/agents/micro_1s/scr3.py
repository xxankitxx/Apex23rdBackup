"""micro_1s screen 3 (found only, minute grid): (a) the push-count exhaustion fade, k plateau; (b) the robust stretched-
move fade (20-min 0.6 em, 60-min 0.7 em; the fade books' rule) split by its one-second texture: a SPIKE (few distinct
pushes, high jump share) or a GRIND (many pushes): does the texture say which stretched moves revert?"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import sim, arena
T = sim.grid()
REC = "--rec" in sys.argv
out = []


def emit_gap(T, m_ce, m_pe, gap):
    """sig_fade-style: any minute the state holds, at most one signal per side per gap seconds (no fresh-stretch need)."""
    ce = np.zeros(len(T), bool); pe = np.zeros(len(T), bool)
    dd = T.day.to_numpy(); ii = T.i.to_numpy()
    last = {}
    for k in np.flatnonzero(np.asarray(m_ce, bool) | np.asarray(m_pe, bool)):
        for side, m, o in (("CE", m_ce, ce), ("PE", m_pe, pe)):
            if m[k] and ii[k] - last.get((dd[k], side), -10 ** 9) >= gap:
                o[k] = True; last[(dd[k], side)] = ii[k]
    return ce, pe


def go(name, ce, pe, lad, gapmode=None, gap=900):
    if gapmode:
        ce, pe = emit_gap(T, np.asarray(ce, bool), np.asarray(pe, bool), gap)
        Tr = sim.run(T, ce, pe, lad=lad, level=True)
    else:
        Tr = sim.run(T, ce, pe, lad=lad, gap=gap)
    R = sim.score(T, Tr, name=f"{name}|{lad}", show=False)
    if REC:
        arena.record("micro_1s", f"{name}|{lad}", R, "scr3 grid screen (found, minute grid, ml_gbm labels)")
    out.extend([r for r in R.to_dict("records") if r["trades"]])


c = T
with np.errstate(invalid="ignore"):
    for k in (27, 33, 36, 40):
        for lad in ("def", "short"):
            go(f"A_pushfade_W900_k{k}", c.nhl900 <= -k, c.nhl900 >= k, lad)
    tot = c.nh900 + c.nl900
    for fr in (0.6, 0.75):
        for nmin in (20, 30):
            sh = c.nhl900 / tot.where(tot > 0)
            for lad in ("def",):
                go(f"A2_pushshare_f{fr}_n{nmin}", (sh <= -fr) & (tot >= nmin), (sh >= fr) & (tot >= nmin), lad)
    # (b) stretched-move fades and their texture
    up20 = c.m20 >= 0.6; dn20 = c.m20 <= -0.6
    up60 = c.m60 >= 0.7; dn60 = c.m60 <= -0.7
    for lad in ("def", "short"):
        go("B0_fade20", dn20, up20, lad, gapmode=True, gap=1200)
        go("B0_fade60", dn60, up60, lad, gapmode=True, gap=3600)
    pushes_with = np.where(c.m20 > 0, c.nh900, c.nl900)          # distinct pushes in the move's direction, 15 min
    q = np.nanquantile(pushes_with[(up20 | dn20).to_numpy()], [1 / 3, 2 / 3])
    print("pushes-with terciles inside stretched-20 minutes:", q)
    for nm, sel in (("spiky", pushes_with <= q[0]), ("mid", (pushes_with > q[0]) & (pushes_with <= q[1])), ("grind", pushes_with > q[1])):
        for lad in ("def", "short"):
            go(f"B1_fade20_{nm}", dn20 & sel, up20 & sel, lad, gapmode=True, gap=1200)
    qj = np.nanquantile(c.jmp300[(up20 | dn20).to_numpy()], [0.5])
    for nm, sel in (("lojump", c.jmp300 <= qj[0]), ("hijump", c.jmp300 > qj[0])):
        go(f"B2_fade20_{nm}", dn20 & sel, up20 & sel, "def", gapmode=True, gap=1200)
    qe = np.nanquantile(c.er1s300[(up20 | dn20).to_numpy()], [0.5])
    for nm, sel in (("loeff", c.er1s300 <= qe[0]), ("hieff", c.er1s300 > qe[0])):
        go(f"B3_fade20_{nm}", dn20 & sel, up20 & sel, "def", gapmode=True, gap=1200)
    # stalled: the session extreme in the move's direction is at least 3 minutes old (the push has stopped)
    age = np.where(c.m20 > 0, c.dayhi_age, c.daylo_age)
    for a in (180, 600):
        go(f"B4_fade20_stalled{a}", dn20 & (age >= a), up20 & (age >= a), "def", gapmode=True, gap=1200)
        go(f"B4_fade20_fresh{a}", dn20 & (age < a), up20 & (age < a), "def", gapmode=True, gap=1200)
R = pd.DataFrame(out)
R.to_csv(os.path.join(HERE, "scr3.csv"), index=False)
cols = ["idea", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day", "h1", "h2", "pooled_gain"]
with pd.option_context("display.width", 250):
    print(R[cols].to_string(index=False))
print("variants", R.idea.nunique())
