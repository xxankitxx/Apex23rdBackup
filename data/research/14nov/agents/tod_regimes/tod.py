"""tod_regimes: one generator that switches its entry rule by the time of day.

Found-split measurement (measure.py / analyze.py, 14 triggers x follow/fade x 5 buckets x 2 day types): from 09:45 to
13:00 breakouts and stretches FAIL (fading them pays: the first break of the opening range, a 10-minute stretch, a new
day extreme), from 13:00 to 14:30 big moves CONTINUE (following a 60-minute stretch, a 20-minute big stretch, a new
day extreme pays), and 09:15-09:45 and after 14:30 nothing pays. The same rule runs on normal and expiry days (only the
exit ladder differs, the arena's default for the day type).

make(cfg) builds a signals(ctx) function. cfg = dict(regimes=[(t_from_s, t_to_s, mode, [trigger names])], z=dict(...)).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import families as F

T0945, T1100, T1300, T1430 = 1800, 6300, 13500, 18900

BASE = dict(regimes=[(T0945, T1300, "fade", ["S10", "ORB15", "DAYX"]), (T1300, T1430, "follow", ["S60", "S20H", "DAYX"])],
            z=dict(S10=0.2, S60=0.5, S20H=0.5, S5=0.15, S20=0.3), exits=None, day_types=("normal", "expiry"))


def _trig(ctx, name, z, cache):
    if name in cache:
        return cache[name]
    D, X = ctx["D"], ctx["X"]
    fs = D["fs"]; em = ctx["meta"]["em"]
    if name == "S5":
        ev = F.stretch(fs, em, 5, z.get("S5", 0.15), 600)
    elif name == "S10":
        ev = F.stretch(fs, em, 10, z.get("S10", 0.2), 600)
    elif name == "S20":
        ev = F.stretch(fs, em, 20, z.get("S20", 0.3), 1200)
    elif name == "S20H":
        ev = F.stretch(fs, em, 20, z.get("S20H", 0.5), 1200)
    elif name == "S60":
        ev = F.stretch(fs, em, 60, z.get("S60", 0.5), 1800)
    elif name == "BRK60":
        ev = F.brk60(fs, X, em)
    elif name == "ORB15":
        ev = F.orb(fs, 900)
    elif name == "DAYX":
        ev = F.dayx(D, X)
    elif name == "TURN":
        ev = F.turn(fs, em, 20, 0.3)
    else:
        raise KeyError(name)
    cache[name] = ev
    return ev


def make(cfg=None, **kw):
    cfg = dict(BASE, **(cfg or {}), **kw)

    def signals(ctx):
        em = ctx["meta"]["em"]
        if not em or em != em:
            return []
        typ = "expiry" if ctx["D"]["dte0"] else "normal"
        if typ not in cfg["day_types"]:
            return []
        out = []; cache = {}
        for a, b, mode, names in cfg["regimes"]:
            for nm in names:
                for i, s in _trig(ctx, nm, cfg["z"], cache):
                    if a <= i < b:
                        tag = f"{mode[:2]}_{nm}"
                        ex = cfg["exits"].get(mode) if cfg.get("exits") else None
                        out.append((i, F.side_of(s, mode), tag, ex) if ex else (i, F.side_of(s, mode), tag))
        out.sort(key=lambda x: x[0])
        return out
    return signals
