"""Shared book-keeping: today's finished paper trades, per book, from s.done only."""
import math, statistics as st
PAIR = ("apex_edge", "spot_orb45")
class B:
    __slots__ = ("name", "tr", "n", "w", "sum", "last", "hi", "lo")
    def __init__(b, name): b.name = name; b.tr = []; b.n = b.w = 0; b.sum = 0.; b.last = 0.; b.hi = b.lo = 0.
    def add(b, x):
        b.tr.append(x); b.n += 1; b.w += x.r > 0; b.sum += x.r; b.last = x.r; b.hi = max(b.hi, b.sum); b.lo = min(b.lo, b.sum)
    @property
    def wr(b): return b.w / b.n
    @property
    def avg(b): return b.sum / b.n
    @property
    def rs(b): return [x.r for x in b.tr]
def table(trs):
    T = {}
    for x in trs:
        if x.book not in T: T[x.book] = B(x.book)
        T[x.book].add(x)
    return T
class Day:
    """everything known about today; asof(t) rebuilds the table as it stood at an earlier clock time"""
    def __init__(m, day): m.day = day; m.k = 0; m.T = {}; m.done = []; m.cache = {}; m.mem = {}
    def feed(m, s):
        for x in s.done[m.k:]:
            if x.book not in m.T: m.T[x.book] = B(x.book)
            m.T[x.book].add(x)
        m.k = len(s.done); m.done = s.done; m.t = s.t; m.min = s.min
    def asof(m, t):
        if t not in m.cache: m.cache[t] = table(x for x in m.done if x.o <= t)
        return m.cache[t]
    def top(m, key, T=None, ok=lambda b: True): return sorted((b for b in (T or m.T).values() if ok(b)), key=key, reverse=True)
def policy(rule, base="first", exit="own", gate=None):
    """rule(m, s, x, b) -> a rank number to take signal x, or None. base: 'first' pair always takes its signals before joiners;
    'none' only the rule's books; 'last' joiners first, then the pair."""
    def make():
        h = {}
        def p(s):
            m = h.get("m")
            if m is None or m.day != s.day: m = h["m"] = Day(s.day)
            m.feed(s)
            if gate and not gate(m, s): return None
            pk = None
            if base != "none":
                for q in PAIR:
                    for k, x in enumerate(s.sigs):
                        if x.book == q and pk is None: pk = k
                if base == "first" and pk is not None: return pk, exit
            best = None
            for k, x in enumerate(s.sigs):
                v = rule(m, s, x, m.T.get(x.book))
                if v is None or v is False: continue
                if best is None or v > best[0]: best = (float(v), k)
            if best: return best[1], exit
            return (pk, exit) if pk is not None else None
        return p
    return make
def policy2(join=None, pair=None, maxj=99, stop=None, order="pair", exit="own"):
    """join(m,s,x,b) -> rank or None for a paper book's signal; pair(m,s,x,b) -> may this pair signal be taken; maxj joiner trades a day;
    stop(m,s) -> True means the account is done for today; order 'pair' = the pair's signal goes before a joiner's."""
    def make():
        h = {}
        def p(s):
            m = h.get("m")
            if m is None or m.day != s.day: m = h["m"] = Day(s.day)
            nj = sum(y.book not in PAIR for y in s.mine)
            if (join is None or nj >= maxj) and not any(x.book in PAIR for x in s.sigs): return None   # nothing we could take
            m.feed(s); m.s = s
            if stop and stop(m, s): return None
            L = []
            for k, x in enumerate(s.sigs):
                b = m.T.get(x.book)
                if x.book in PAIR:
                    if pair is None or pair(m, s, x, b): L.append((1 if order == "pair" else -1, -PAIR.index(x.book), -k, k))
                elif join and nj < maxj:
                    v = join(m, s, x, b)
                    if v is not None and v is not False: L.append((0, float(v), -k, k))
            return (max(L)[3], exit) if L else None
        return p
    return make
def share(rs, least=5): return 100 * sum(r > 0 for r in rs) / len(rs) if len(rs) >= least else None
def opp(m, x, since=0): return share([y.r for y in m.done if y.rr != x.rr and y.o > since])
def same(m, x, since=0): return share([y.r for y in m.done if y.rr == x.rr and y.o > since])
def pairsum(m): return sum(m.T[q].sum for q in PAIR if q in m.T)
