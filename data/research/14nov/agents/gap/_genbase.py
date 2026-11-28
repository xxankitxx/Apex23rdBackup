"""shared bits for the gap generators: 1-minute bars of the session (future minus the day's basis) and the
spot-corrected opening gap in day-sigmas. Bar k's close is known at second 60k+59 (the decision second)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, lab1s
_KS = None


def bars(ctx):
    global _KS
    m = lab1s.meta()
    if _KS is None:
        _KS = sorted(m)
    d = ctx["day"]
    if d not in m or _KS.index(d) == 0:
        return None
    D = m[d]; P = m[_KS[_KS.index(d) - 1]]
    if not D.get("em"):
        return None
    b = D["basis"]; o, h, l, c = (np.asarray(D[k], float) - b for k in "ohlc")
    pcs = P["c"][-1] - P["basis"]
    return dict(o=o, h=h, l=l, c=c, pc=pcs, ph=P["h"].max() - P["basis"], pl=P["l"].min() - P["basis"], em=D["em"],
                g=(o[0] - pcs) / D["em"], dte=D["dte"])
