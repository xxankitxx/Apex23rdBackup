"""Round 5: neighbours of 'entries from hour H: from minute M the trade is sold the first second its bid is X %+ over the entry'."""
from lib import *
import time as _t
def late(H, who=None):
    return lambda d, b, t: hr(t) >= H and (who is None or (fam(b) == "Leader") == (who == "lead"))
V = [(f"late{H}_m{M}_x{X}", late(H), M, X) for H in (13, 13.5, 14, 14.5) for M in (2, 3, 5, 7, 10) for X in (2, 3, 4, 5)]
V += [(f"late14{w}_m{M}_x{X}", late(14, w), M, X) for w in ("lead", "rest") for M in (3, 5, 7) for X in (2, 3, 4)]
V += [(f"late{H}_m{M}_x{X}", late(H), M, X) for H in (13.75, 14.25) for M in (3, 5, 7) for X in (2, 3, 4)]
V += [(f"late14_m{M}_x{X}", late(14), M, X) for M in (4, 6) for X in (2.5, 3, 3.5)]
part = int(os.environ.get("PART", "0")); n = 40; V = V[part * n:(part + 1) * n]; out = []; t0 = _t.time()
for nm, c, M, X in V:
    by, ref, o, t2 = show(nm, xform=exit_x(c, "tpd", X, M=M), two=False); out.append(brief(nm, o))
json.dump(out, open(os.path.join(HERE, f"r5_{part}.json"), "w"), indent=1); print("secs", round(_t.time() - t0), "of", len(V))
