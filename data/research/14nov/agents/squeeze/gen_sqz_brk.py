"""squeeze agent, the theme's own hypothesis (REJECTED on found): buy the break of a compressed box.
Boxes of 5, 10, 20, 30 minutes with width <= 0.7 x the day's one-sigma move scaled to W, frozen at the first poke
out, break = 2 points beyond the frozen edge; buy WITH the break; the champion's normal ladder. Normal days only.
Found (table replay of the zr <= 1.6 event net filtered to zr <= 0.7, recorded as brk_z07_all_N; this generator re-arms on
compressed pokes only, so its count can differ slightly): 547 trades, 6.1 a day, -1.50 % a trade,
day_sum -750.6, t -2.29; pooled with the champion -512.1. Not taken out of sample."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\squeeze")
import sqlib as S


def signals(ctx):
    D = ctx["D"]
    if D["dte0"] or not ctx["meta"].get("em"):
        return []
    sig = S.sigma_ps(D["fs"], 3600)
    out = []
    for W in (300, 600, 1200, 1800):
        out += [(int(i), side, f"sq{W // 60}") for (i, side, hb, lb, zr, zrv) in S.break_events(ctx, W, 0.7, sig=sig)]
    return sorted(out)
