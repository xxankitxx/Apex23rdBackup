"""Agreement between books. A family is a group of books that share one idea, read from the book names, so thirty copies of one book count once."""
import re
from collections import Counter, defaultdict
_f = {}
def fam(b):
    if b not in _f: _f[b] = _fam(re.sub(r"_r00\d$", "", b))
    return _f[b]
def _fam(b):
    if "c20" in b: return "c20"
    for p, n in (("t28", "t28"), ("lvl", "level"), ("spot_dual", "level"), ("spot_dc12", "dc12"), ("n01_ctl_price", "minute"), ("n02", "minute"), ("n06_ctl", "minute"), ("n01", "flow"), ("n06", "flow"), ("p0", "chooser"),
                 ("s01", "lead"), ("fade_switch", "fswitch"), ("fade", "fade"), ("orbfade", "fade"), ("rev_", "fade"), ("edge_gate", "pull"), ("apex_edge", "pull"), ("spot_pb45", "pull"),
                 ("edge_b", "break"), ("spot_orb45", "break"), ("noise", "break"), ("ch_break", "break"), ("adv", "break"), ("sq", "break"), ("thr", "thrust")):
        if b.startswith(p): return n
    return "mom" if re.match(r"(m\d|gap\d)", b) else b
CROWD = {"minute", "fswitch", "chooser"}                                        # the busy books that signal every few minutes
APEX, ORB, LEAD = "apex_edge", "spot_orb45", "c20_9s"
def opp(r): return "PE" if r == "CE" else "CE"
class V:
    """Votes seen at one second. Everything is about the books only."""
    def __init__(v, s): v.s = s
    def rec(v, rr, m=15): return [x for x in v.s.recent if x.rr == rr and x.i >= v.s.t - 60 * m]
    def rf(v, rr, m=15): return {fam(x.book) for x in v.rec(rr, m)}
    def lv(v, rr): return [x for x in v.s.live if x.rr == rr]
    def lf(v, rr): return {fam(x.book) for x in v.lv(rr)}
    def net(v, rr): return len(v.lf(rr)) - len(v.lf(opp(rr)))
    def crowd(v, rr): return sum(1 if x.rr == rr else -1 for x in v.s.recent if fam(x.book) in CROWD)
    def now(v, rr): return {fam(x.book) for x in v.s.sigs if x.rr == rr}
    def at(v, m):                                                               # books in a trade m minutes ago, read back from finished and open trades
        q = v.s.t - 60 * m
        return [x for x in v.s.done if x.i <= q < x.o] + [x for x in v.s.live if x.i <= q]
    def netat(v, rr, m): L = v.at(m); return len({fam(x.book) for x in L if x.rr == rr}) - len({fam(x.book) for x in L if x.rr != rr})
    def ended(v, rr, m): return [x for x in v.s.done if x.rr == rr and x.o > v.s.t - 60 * m]
def panel(*seats):
    """seats: (which, test, exit) in order of rank; which = a book name or a function of the book name; test(v, x) says yes or no."""
    def make():
        def p(s):
            v = V(s)
            for who, ok, ex in seats:
                for k, x in enumerate(s.sigs):
                    if (x.book == who if isinstance(who, str) else who(x.book)) and (ok is None or ok(v, x)): return k, ex(v, x) if callable(ex) else ex
        return p
    return make
def both(ok, ex="own"): return (APEX, ok, ex), (ORB, ok, ex)
def inf(*F): return lambda b: fam(b) in F
PAIR = both(None)
anyb = lambda b: True
MECHS = []
def add(name, how, make): MECHS.append(dict(name=name, how=how, make=make))
