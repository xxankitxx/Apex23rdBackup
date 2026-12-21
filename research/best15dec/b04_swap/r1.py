"""Round 1: a fixed profit take for one named book in one named condition (known at entry)."""
import json, os, sys
from lib import *
C = {
 "lead_exp": lambda d, b, t: fam(b) == "Leader" and dte(d) == 0,
 "lead_exp_am": lambda d, b, t: fam(b) == "Leader" and dte(d) == 0 and hr(t) < 11.5,
 "lead_exp_pm": lambda d, b, t: fam(b) == "Leader" and dte(d) == 0 and hr(t) >= 11.5,
 "lead_far": lambda d, b, t: fam(b) == "Leader" and dte(d) >= 4,
 "lead_14h": lambda d, b, t: fam(b) == "Leader" and hr(t) >= 14,
 "brk_all": lambda d, b, t: b == "noise_brk",
 "brk_pre13": lambda d, b, t: b == "noise_brk" and hr(t) < 13,
 "brk_dte1": lambda d, b, t: b == "noise_brk" and dte(d) == 1,
 "edge_far": lambda d, b, t: b == "apex_edge" and dte(d) >= 4,
 "edge_all": lambda d, b, t: b == "apex_edge",
 "all_14h": lambda d, b, t: hr(t) >= 14,
 "all_far": lambda d, b, t: dte(d) >= 5,
}
out = []
which = sys.argv[1:] if False else None
import sys as _s
names = list(C)
part = int(os.environ.get("PART", "0")); names = names[part::3]
for cn in names:
    for X in (6, 8, 10, 12, 15, 18):
        nm = f"tp{X}_{cn}"; by, ref, o, t2 = show(nm, xform=exit_x(C[cn], "tp", X)); out.append(brief(nm, o, t2))
json.dump(out, open(os.path.join(HERE, f"r1_{part}.json"), "w"), indent=1)
