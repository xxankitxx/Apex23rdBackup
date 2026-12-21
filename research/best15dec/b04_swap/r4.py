"""Round 4: conditional exits other than a plain take: future crosses back over its entry level (futx), a holding cap (hold),
a small take that only starts after M minutes (tpd), for one named book / kind of day."""
from lib import *
import time as _t
C = {
 "lead_exp": lambda d, b, t: fam(b) == "Leader" and dte(d) == 0,
 "lead_notexp": lambda d, b, t: fam(b) == "Leader" and dte(d) > 0,
 "lead_far": lambda d, b, t: fam(b) == "Leader" and dte(d) >= 4,
 "lead_14h": lambda d, b, t: fam(b) == "Leader" and hr(t) >= 14,
 "brk": lambda d, b, t: b == "noise_brk",
 "brk_pre13": lambda d, b, t: b == "noise_brk" and hr(t) < 13,
 "edge": lambda d, b, t: b == "apex_edge",
 "edge_far": lambda d, b, t: b == "apex_edge" and dte(d) >= 4,
 "orb": lambda d, b, t: b == "spot_orb45",
 "orb_pe": lambda d, b, t: b == "spot_orb45" and t["rr"] == "PE",
 "all_far": lambda d, b, t: dte(d) >= 5,
 "all_14h": lambda d, b, t: hr(t) >= 14,
}
V = []
for cn in C:
    for Y in (5, 10, 20, 30): V.append((f"futx{Y}_{cn}", cn, "futx", dict(X=None, Y=Y)))
for cn in ("brk", "brk_pre13", "edge", "edge_far", "orb", "orb_pe", "lead_far", "lead_14h", "lead_notexp", "all_far", "all_14h"):
    for M in (5, 10, 15):
        for X in (3, 5, 8): V.append((f"tpd{M}m{X}_{cn}", cn, "tpd", dict(X=X, M=M)))
for cn in ("brk", "brk_pre13", "edge_far", "orb_pe", "lead_far", "lead_14h", "lead_exp", "all_far", "all_14h"):
    for M in (10, 20, 30, 45): V.append((f"hold{M}_{cn}", cn, "hold", dict(X=None, M=M)))
part = int(os.environ.get("PART", "0")); n = int(os.environ.get("NB", "14")); V = (V[99:][(part - 2) * n:(part - 1) * n] if part >= 2 else V[14:99] if part else V[:14]); out = []; t0 = _t.time()
for nm, cn, kind, kw in V:
    by, ref, o, t2 = show(nm, xform=exit_x(C[cn], kind, **kw), two=False); out.append(brief(nm, o))
json.dump(out, open(os.path.join(HERE, f"r4_{part}.json"), "w"), indent=1); print("secs", round(_t.time() - t0), "of", len(V))
