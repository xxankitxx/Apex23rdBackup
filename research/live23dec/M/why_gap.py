"""Why do rebuilt minute bars score below true seconds on the 45 recorded sessions? Rules untouched, only the data feed changes.
A true index + rebuilt options; B rebuilt index + true options; C / D true options, true index arriving 1 / 2 s later; Z = true both."""
import sys, json, numpy as np
sys.argv = ["sim.py"]
import sim
from sim import *
import re
src = open(os.path.join(HERE, "tables.py"), encoding="utf-8").read(); ns = {"__file__": os.path.join(HERE, "tables.py")}
exec(src[:src.index("W = open(")], ns); exec(src[src.index("def fees"):src.index("def sel(")].replace("say(", "print("), ns)
days = sorted(json.loads(l)["day"] for l in open(os.path.join(OUT, "rec.jsonl")))
R = {k: {} for k in "ABCDZ"}
def copy(a, spot, P):
    s = Sess(); s.__dict__.update(a.__dict__); s.spot = spot; s.P = P; return s
for d in days:
    t, g = load_rec(d, False), load_rec(d, True)
    o = finish(Sess(), d, t.exp, t.spot, t.bars, None, t.prior)
    late = lambda n: np.r_[np.full(n, t.spot[0]), t.spot[:-n]]
    for k, s in (("Z", t), ("A", o), ("B", copy(g, g.spot, t.P)), ("C", copy(t, late(1), t.P)), ("D", copy(t, late(2), t.P))):
        C = context(s); R[k][d] = {f"{b}:path": play(s, b, C, "path")[0] for b in BOOKS}
    print(d, flush=True, file=sys.stderr)
json.dump(R, open(os.path.join(OUT, "why_gap.json"), "w")); print(ns["HD"])
for k, n in (("Z", "true seconds"), ("A", "true index, rebuilt options"), ("B", "rebuilt index, true options"), ("C", "index 1 s later"), ("D", "index 2 s later")):
    for bs, bn in ((BOOKS, "pair"), (BOOKS[:1], "apex_edge"), (BOOKS[1:], "spot_orb45")):
        ns["line"](f"{n}: {bn}"[:44], ns["summ"]([(d, ns["pair"](R[k][d], "path", bs)) for d in days]))
