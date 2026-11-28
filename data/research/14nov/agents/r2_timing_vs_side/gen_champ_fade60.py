"""r2_timing_vs_side finalist F2 - the champion's TIMING with a new SIDE rule.
The champion's own entry seconds (gen_champion: normal days the 20-minute pullback, expiry days the 10-minute
breakout), but the side is the 60-minute fade: buy the PE when the forward is above where it was 60 minutes ago,
the CE when below (lab1s X["mom3600"] at the signal second); the champion's own side in the first hour (no
60-minute move yet). Chosen on found at the champion's seconds against a coin and the champion's side; the
champion's default ladders."""
import sys
sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work"); sys.path.insert(0, r"D:/ApexOptions")
import arena
_champ = arena.load_gen(r"D:\ApexOptions\data\research\14nov\work\gen_champion.py")


def signals(ctx):
    m60 = ctx["X"]["mom3600"]
    out = []
    for s in _champ(ctx):
        i = int(s[0]); m = m60[i]
        side = s[1] if not (m == m) or m == 0 else ("PE" if m > 0 else "CE")
        out.append((i, side, "champ_f60"))
    return out
