"""rp_lib (theme r2_regime_pool, round 2): the regime-switched account's building blocks.

Every candidate entry of every family is tagged with the 2-state HMM's P(busy) known at its decision second
(regime_lib.p_busy on the 1-minute closes c[k] = fs[60k+59], k = (i-59)//60, so only seconds <= i are read).
Families (each is an unchanged round-1 generator or the champion's own entries):
  champ  gen_champion.py (normal: 20-min pullback; expiry: 10-min breakout)
  f10/w10  the 10-minute 0.2-em stretch, faded / followed (regime_lib.stretches)
  f60/w60  the 60-minute 0.5-em stretch, faded / followed
  orb    opening/gen_orb_late.py (normal days)
  xf     squeeze/gen_xfade.py (normal days, its own exits)
  f3     exits_fade/gen_fade3_tp20.py (the three four-year fades, fixed-target ladder)
"""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\regime")
import numpy as np
import arena
import regime_lib as RL

A = r"D:\ApexOptions\data\research\14nov\agents"
GENS = {"champ": r"D:\ApexOptions\data\research\14nov\work\gen_champion.py",
        "orb": A + r"\opening\gen_orb_late.py",
        "xf": A + r"\squeeze\gen_xfade.py",
        "f3": A + r"\exits_fade\gen_fade3_tp20.py"}
_G = {}


def gen(name):
    if name not in _G:
        _G[name] = arena.load_gen(GENS[name])
    return _G[name]


def state(ctx):
    """(c, pb): the minute closes and P(busy | minutes <= k); None if no em."""
    em = ctx["meta"].get("em")
    if not em or em != em:
        return None, None
    c = RL.closes(ctx["D"])
    return c, RL.p_busy(c, em)


def pb_at(pb, i):
    k = (int(i) - 59) // 60
    if k < 0 or k >= len(pb):
        return np.nan
    return float(pb[k])


def candidates(ctx):
    """[(i, side, tag, exits, fam)] of every family, all states (the switch is applied later)."""
    D = ctx["D"]; em = ctx["meta"].get("em")
    out = []
    for s in gen("champ")(ctx) or []:
        out.append((int(s[0]), s[1], "champ", dict(s[3]) if len(s) > 3 and s[3] else {}, "champ"))
    if em and em == em:
        c = RL.closes(D)
        for W, z in ((10, 0.2), (60, 0.5)):
            for m, sg in RL.stretches(c, em, W, z):
                i = 60 * m + 59
                out.append((i, "CE" if sg < 0 else "PE", f"f{W}", {}, f"f{W}"))      # fade
                out.append((i, "CE" if sg > 0 else "PE", f"w{W}", {}, f"w{W}"))      # follow
    for name in ("orb", "xf", "f3"):
        for s in gen(name)(ctx) or []:
            out.append((int(s[0]), s[1], name, dict(s[3]) if len(s) > 3 and s[3] else {}, name))
    return out
