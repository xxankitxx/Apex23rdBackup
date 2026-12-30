"""Fifty ways to let books in and out by MARKET STATE. A policy sees the state only at moments the account is flat and some book signals."""
import math
A, O, L, E, Q, T, B = "apex_edge", "spot_orb45", "c20_9s", "edge_bracket_only", "sq_expand", "t28_st20", "spot_pb45"
PAIR = (A, O); PAL = (A, O, L); ALL = (A, O, L, E, Q, T)
GOOD = (A, O, L, E, Q, T, B)                                                # one book from each family that is not a copy of another
med = lambda v: sorted(v)[len(v) // 2] if v else None
class C:
    """Memory of one policy: today's state readings, one per signal second, always turned to an up/down view of the market."""
    def __init__(c): c.day = None; c.old = []; c.know = []; c.v = {}
    def see(c, s):
        if c.day != s.day:
            if c.day is not None: c.old.append(c.h)
            c.day = s.day; c.h = []; c.f = {}; c.n = 0; c.today = []; c.v = {}
        x = s.sigs[0]; f = x.f
        for x_ in s.sigs: c.f[(x_.book, x_.rr, s.t)] = x_.f
        if f.get("regime") is None: return
        u = 1 if x.rr == "CE" else -1; b = f["breadth_dir"]
        c.h.append(dict(t=s.t, reg=f["regime"], vix=f["vix"], rv=f["rv15_spot"], er=f["er60"], rng=f["range_vs_norm"], gex=f["gex_regime"], spr=f["spread_pct"],
            br=None if b is None else (b if u > 0 else 1 - b), mv=None if f["day_move"] is None else u * f["day_move"], m3=None if f["mv300"] is None else u * f["mv300"],
            vw=None if f["vwap_side_with"] is None else (f["vwap_side_with"] == (u > 0))))
    def grade(c, s):                                                        # finished paper trades joined to the state they were born in
        d = s.done
        for x in d[c.n:]:
            f = c.f.get((x.book, x.rr, x.i))
            if f is not None and f.get("regime") is not None: c.today.append((x.book, f, x.r)); c.know += [(x.book, f, x.r)] * (x.book in GOOD)
        c.n = len(d)
    def last(c, k, t, mins, skip=0): return [z[k] for z in c.h if t - 60 * mins <= z["t"] <= t - 60 * skip and z[k] is not None]
def P(fn, books=PAIR, ex="own", grade=False):
    """fn(s, c, x) -> False/None to refuse, True to take with ex, or the name of an exit. books = order of preference, or a function of (s, c)."""
    def mk():
        c = C()
        def p(s):
            c.see(s)
            if grade: c.grade(s)
            if not c.h: return
            for b in (books(s, c) if callable(books) else books):
                for k, x in enumerate(s.sigs):
                    if x.book == b:
                        a = fn(s, c, x)
                        if a: return k, (a if isinstance(a, str) else ex)
        return p
    return mk
def lo(x, k, v): return x.f.get(k) is None or x.f[k] <= v
def hi(x, k, v): return x.f.get(k) is None or x.f[k] >= v
up = lambda x: x.rr == "CE"
MECHS = []
def M(name, how, make): MECHS.append(dict(name=name, how=how, make=make))
