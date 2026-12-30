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
# ---- building blocks. In the sentences: Pullback = apex_edge, Opening range = spot_orb45, Leader = c20_9s, motion = the last 15 minutes' realised movement (rv15_spot)
BAD = ("RANGE", "EXHAUSTION"); sg = lambda x: 1 if up(x) else -1; yes = lambda s, c, x: True
def both(*f): return lambda s, c, x: all(q(s, c, x) for q in f)
def norest(s, c, x): return x.f["regime"] not in BAD
def alive(s, c, x): v = c.last("rv", s.t, 400); return len(v) < 20 or v[-1] >= .8 * med(v)
def coil(s, c, x): return x.book != L or lo(x, "er60", .12)
def norest_pair(s, c, x): return x.book == L or norest(s, c, x)
def orb_push(s, c, x): return x.book != O or hi(x, "mv300", 15)
def extreme(s, c, x): return x.f["breadth_dir"] is None or abs(x.f["breadth_dir"] - .5) >= .25
def latch_b(s, c, x):                                                       # +1 breadth has latched on this trade's side, -1 on the other, 0 not latched
    st = 0
    for z in c.h:
        if z["br"] is None: continue
        if z["br"] >= .75: st = 1
        elif z["br"] <= .25: st = -1
        elif st == 1 and z["br"] < .5 or st == -1 and z["br"] > .5: st = 0
    return st * sg(x)
def slope(key, m, way, tol=0.):
    def f(s, c, x): v = c.last(key, s.t, m); return len(v) < 4 or way * (v[-1] - v[0]) >= tol
    return f
def versus5(key, name, k):
    def f(s, c, x):
        o = [q for q in (med([z[key] for z in d if z[key] is not None]) for d in c.old[-5:]) if q]
        return not o or x.f[name] is None or x.f[name] >= k * med(o)
    return f
def flips(key, cut, n):
    def f(s, c, x): v = [z > cut for z in c.last(key, s.t, 60)]; return sum(a != b for a, b in zip(v, v[1:])) <= n
    return f
def bymap(d, k="reg"): return lambda s, c: d.get(c.h[-1][k], ())
RMAP = {"WARMING": PAIR, "UNCERTAIN": (A, T, E), "COMPRESSION": (A, O, Q), "DIRECTIONAL": PAIR, "BREAKOUT": (O, E), "RANGE": (L,)}
def fresh_range(s, c, x): v = c.last("rng", s.t, 400); return not v or v[-1] <= 1 or min(v[-30:]) < 1
def vixdrift(s, c, x): v = [z["vix"] for z in c.h if z["vix"]]; return not v or (v[-1] <= v[0]) == up(x)
def vixmap(s, c): v = c.h[-1]["vix"]; return (Q, L, O) if v is not None and v < 15.5 else PAIR
def votes(s, c, x):
    f = x.f; g = lambda k, d: d if f[k] is None else f[k]
    return sum([norest(s, c, x), bool(f["vwap_side_with"]), g("rv15_spot", 10) >= 9, g("range_vs_norm", 1) <= 1.4, g("spread_pct", .2) >= .18, g("er60", .1) <= .2]) >= 5
def spread(s, c, x): v = c.last("spr", s.t, 400); return len(v) < 20 or x.f["spread_pct"] is None or x.f["spread_pct"] >= .9 * med(v)
def agree(s, c, x): f = x.f; return f["breadth_dir"] is None or f["day_move"] is None or (f["breadth_dir"] > .5) == (f["day_move"] > 0)
def after_loss(key):                                                        # after a losing trade the state must differ from the state the loser was bought in
    def f(s, c, x):
        if s.mine: c.v["bad"] = c.v.get("in") if s.mine[-1].r <= 0 else None
        if c.v.get("bad") is not None and c.v["bad"] == key(x): return False
        c.v["in"] = key(x); return True
    return f
def book_barred(s, c, x): r = [(g, v) for b, g, v in c.today if b == x.book]; return not r or r[-1][1] > 0 or r[-1][0]["vwap_side_with"] != x.f["vwap_side_with"]
def paid_today(key, n, thr):
    def f(s, c, x): r = [v for b, g, v in c.today if key(g) == key(x.f)]; return len(r) < n or sum(v > 0 for v in r) >= thr * len(r)
    return f
def table(s, c, x): r = [v for b, g, v in c.know if b == x.book and g["vwap_side_with"] == x.f["vwap_side_with"]]; return len(r) < 3 or sum(r) >= 0
def dist(f, g):
    d = 0
    for k, w in (("rv15_spot", 3), ("breadth_dir", .3), ("er60", .1), ("range_vs_norm", .4), ("mv300", 20), ("vix", 1)): d += ((f[k] - g[k]) / w) ** 2 if f.get(k) is not None and g.get(k) is not None else 1
    return d + sum(2 * (f[k] != g[k]) for k in ("gex_regime", "regime", "vwap_side_with"))
def knn(s, c, x): z = sorted(((dist(x.f, g), r) for b, g, r in c.know), key=lambda q: q[0])[:7]; return len(z) < 7 or sum(r > 0 for d, r in z) >= 4
def familiar(s, c, x): return len(c.know) < 60 or sorted(dist(x.f, g) for b, g, r in c.know)[4] <= 8
def bayes(s, c, x):
    if len(c.know) < 80: return True
    K = [lambda g: g["regime"], lambda g: g["vwap_side_with"], lambda g: g["gex_regime"], lambda g: (g["rv15_spot"] or 10) > 10, lambda g: (g["breadth_dir"] or .5) > .5, lambda g: (g["er60"] or .13) > .13, lambda g: (g["range_vs_norm"] or 1) > 1]
    W = [g for b, g, r in c.know if r > 0]; Z = [g for b, g, r in c.know if r <= 0]
    return sum(math.log((sum(k(g) == k(x.f) for g in W) + 5) / (len(W) + 10) / ((sum(k(g) == k(x.f) for g in Z) + 5) / (len(Z) + 10))) for k in K) >= 0
def learnt_books(s, c):
    if len(c.know) <= 150: return PAIR
    ck = (len(c.know), c.h[-1]["reg"])
    if c.v.get("ck") != ck:
        R = {}
        for b, g, r in c.know:
            if g["regime"] == ck[1]: R.setdefault(b, []).append(r)
        m = {b: sum(v) / (len(v) + 5) for b, v in R.items()}; c.v["ck"] = ck; c.v["cv"] = [b for b in sorted(m, key=lambda b: (-m[b], GOOD.index(b))) if m[b] > 0][:3]
    return c.v["cv"]
def open_width(s, c):
    if "p" not in c.v:
        r = [z["rng"] for z in c.h if z["rng"]]
        if s.min < 40 or not r: return PAIR
        c.v["p"] = PAIR if med(r) > 1 else PAL
    return c.v["p"]
def open_mix(s, c):
    if s.min < 45: return PAIR
    if "p" not in c.v: c.v["p"] = (A,) if sum(z["reg"] in BAD for z in c.h) > .4 * len(c.h) else PAL
    return c.v["p"]
def spent(s, c, x): v = c.last("m3", s.t, 15); return x.book != L or not v or (max(abs(z) for z in v) >= 30 and abs(v[-1]) <= 20)
def squeeze(s, c, x): r = c.last("reg", s.t, 20); return x.book != L or (r[-1] in ("DIRECTIONAL", "BREAKOUT") and "COMPRESSION" in r)
def once(s, c, x):
    u = c.v.setdefault("u", set()); k = c.h[-1]["reg"]
    if k in u: return False
    u.add(k); return True
def tree(s, c, x):
    if x.f["regime"] in BAD: return x.book == L and lo(x, "er60", .12)
    return bool(x.f["vwap_side_with"]) or (x.f["rv15_spot"] or 0) >= 10
# ---- the fifty: 42 single ideas, then 8 combinations
M("rest in range and exhaustion", "The pair trades unless the market reading is RANGE or EXHAUSTION.", P(norest))
M("book map by market reading", "The market reading picks the books: warming or directional = the pair; uncertain = Pullback, t28_st20, edge_bracket_only; compression = the pair and sq_expand; breakout = Opening range and edge_bracket_only; range = the Leader only; exhaustion = nobody.", P(yes, bymap(RMAP)))
M("market still alive", "The pair and the Leader trade only while motion is at least 0.8 of its own middle value so far today.", P(alive, PAL))
M("motion picking up", "The pair trades only if motion is no more than half a point below where it was 20 minutes ago.", P(slope("rv", 20, 1, -.5)))
M("motion beats VIX", "The pair trades only when motion is at least as high as VIX, so the market moves more than the options charge for.", P(lambda s, c, x: not x.f["rv15_spot"] or x.f["rv15_spot"] >= x.f["vix"]))
M("motion against last five days", "The pair trades only when motion is at least 0.9 of the middle value of the last five sessions.", P(versus5("rv", "rv15_spot", .9)))
M("coiled Leader", "The pair trades freely and the Leader joins only when the last hour went nowhere in net terms (er60 at most 0.12).", P(coil, PAL))
M("not after the range is used", "The pair and the Leader trade only while today's range is at most 1.4 times normal.", P(lambda s, c, x: lo(x, "range_vs_norm", 1.4), PAL))
M("range just crossing normal", "The pair and the Leader trade while the range is below normal, or was below normal within the last 30 readings.", P(fresh_range, PAL))
M("one-sided breadth", "The pair trades only when at least 75 % of the stocks are on one side, whichever side.", P(extreme))
M("breadth latch", "Breadth latches on a side at 75 % and lets go at 50 %; Opening range and Leader may not trade against a latched side; Pullback is free.", P(lambda s, c, x: x.book == A or latch_b(s, c, x) >= 0, PAL))
M("Opening range needs breadth", "Opening range trades only with at least 80 % of stocks on its side; Pullback is free.", P(lambda s, c, x: x.book != O or hi(x, "breadth_dir", .8)))
M("Opening range needs a push", "Opening range trades only if the five-minute reading (mv300) is at least 15 its way; Pullback is free.", P(orb_push))
M("Opening range needs a used range", "Opening range trades only once the day's range is at least 0.77 of normal; Pullback is free.", P(lambda s, c, x: x.book != O or hi(x, "range_vs_norm", .77)))
M("VIX drift picks the side", "VIX at or below its first reading today allows calls only, above it puts only, for the pair and the Leader.", P(vixdrift, PAL))
M("VIX level picks the books", "VIX under 15.5 uses sq_expand, Leader and Opening range; otherwise the pair.", P(yes, vixmap))
M("VIX against last five days", "The pair trades only when VIX is at or above its middle value of the last five sessions.", P(versus5("vix", "vix", 1)))
M("five of six votes", "Six books trade if five of six hold: not range/exhaustion, right side of VWAP, motion 9+, range at most 1.4 of normal, spread 0.18 %+, er60 at most 0.2.", P(votes, ALL))
M("spread not pinched", "The pair and the Leader trade only when the option spread is at least 0.9 of its middle value today.", P(spread, PAL))
M("right side of VWAP", "The pair and the Leader trade only on the side of VWAP they are betting on.", P(lambda s, c, x: bool(x.f["vwap_side_with"]), PAL))
M("VWAP chop counter", "The pair stands aside when price has changed sides of VWAP more than four times in the last hour's readings.", P(flips("vw", .5, 4)))
M("breadth chop counter", "The pair and the Leader stand aside when the majority of stocks has changed sides more than four times in the last hour's readings.", P(flips("br", .5, 4), PAL))
M("no chasing", "The pair and the Leader may not buy when the day has already gone more than 150 points their way.", P(lambda s, c, x: lo(x, "day_move", 150), PAL))
M("breadth and index agree", "The pair and the Leader trade only when most stocks and the index's day move point the same way.", P(agree, PAL))
M("after a loss, other side of VWAP state", "After a losing trade the next one must differ from it in side (call or put) or in being with or against VWAP; pair and Leader.", P(after_loss(lambda x: (x.rr, x.f["vwap_side_with"])), PAL))
M("after a loss, new market reading", "After a losing trade nothing is bought until the market reading differs from the one the loser was bought in; pair and Leader.", P(after_loss(lambda x: x.f["regime"]), PAL))
M("book barred where it last lost", "Each of the three books is out while the VWAP state (with or against) is the one its own last paper trade today lost in.", P(book_barred, PAL, grade=True))
M("does this reading pay today", "The pair trades unless paper trades born today in the present market reading (10 or more) won under 40 %.", P(paid_today(lambda g: g["regime"], 10, .4), grade=True))
M("does this breadth side pay today", "The pair trades unless paper trades born today on the same side of breadth, with or against the crowd (15 or more), won under 45 %.", P(paid_today(lambda g: (g["breadth_dir"] or .5) > .5, 15, .45), grade=True))
M("record by VWAP state", "A pair book trades with or against VWAP only if its own remembered trades in that VWAP state add up to zero or better.", P(table, grade=True))
M("seven most similar moments", "The pair and the Leader trade only if at least four of the seven most similar remembered moments won.", P(knn, PAL, grade=True))
M("odds from seven readings", "The pair trades only if seven market readings together say winner more than loser on the remembered trades (simple odds sum).", P(bayes, grade=True))
M("familiar markets only", "The pair and the Leader trade only when the present state is close to at least five remembered moments.", P(familiar, PAL, grade=True))
M("books learnt per reading", "For the present market reading, use the three of seven books with the best remembered average there; the pair until 150 trades are remembered.", P(yes, learnt_books, grade=True))
M("quick profit when stretched", "The pair and the Leader always trade; if the range is over 1.2 of normal sell at +10 %, else the book's own exit.", P(lambda s, c, x: "sell +10" if (x.f["range_vs_norm"] or 0) > 1.2 else "own", PAL))
M("quick exits in a range", "The pair always trades; in RANGE or EXHAUSTION sell at +10 % or -10 %, else the book's own exit.", P(lambda s, c, x: "sell +10, stop -10" if x.f["regime"] in BAD else "own"))
M("narrow start adds the Leader", "At the first signal after 40 minutes, if the middle range reading is at most normal the Leader joins for the day; else the pair alone.", P(yes, open_width))
M("choppy start sends two home", "At the first signal after 45 minutes, if over 40 % of readings were range or exhaustion only Pullback trades that day; else the pair and the Leader.", P(yes, open_mix))
M("Leader after a spent push", "The pair is free; the Leader joins only if a five-minute push of 30+ happened in the last 15 minutes and is now under 20.", P(spent, PAL))
M("Leader out of a squeeze", "The pair is free; the Leader joins only if the reading is directional or breakout and was compression within 20 minutes.", P(squeeze, PAL))
M("one trade per market reading", "Six books, but only one trade a day in each market reading.", P(once, ALL))
M("dealer-position map", "When option positioning dampens or amplifies moves use Pullback, t28_st20 and Opening range; when mixed use the pair and the Leader.", P(yes, lambda s, c: (A, T, O) if c.h[-1]["gex"] != "MIXED" else PAL))
M("C1 alive, no range, coiled Leader", "Motion must be at least 0.8 of its middle value today; then the pair trades outside RANGE and EXHAUSTION, and the Leader trades when er60 is at most 0.12.", P(both(alive, norest_pair, coil), PAL))
M("C2 the same with a pushed Opening range", "As C1, and Opening range also needs a five-minute reading of 15 or more its way.", P(both(alive, norest_pair, coil, orb_push), PAL))
M("C3 book map while alive", "The book map by market reading, used only while motion is at least 0.8 of its middle value today.", P(alive, bymap(RMAP)))
M("C4 pair, no range, pushed", "The pair outside RANGE and EXHAUSTION, and Opening range needs a five-minute reading of 15 or more its way.", P(both(norest, orb_push)))
M("C5 pair, no range, breadth latched", "The pair outside RANGE and EXHAUSTION, and only while breadth is latched on either side (on at 75 %, off at 50 %).", P(both(norest, lambda s, c, x: latch_b(s, c, x) != 0)))
M("C6 pair, no range, one-sided breadth", "The pair outside RANGE and EXHAUSTION, and only with 75 % or more of stocks on one side.", P(both(norest, extreme)))
M("C7 no range, coiled Leader", "The pair outside RANGE and EXHAUSTION; the Leader when er60 is at most 0.12.", P(both(norest_pair, coil), PAL))
M("C8 three-question tree", "In RANGE or EXHAUSTION only a coiled Leader (er60 at most 0.12); otherwise the pair and the Leader, on the right side of VWAP or with motion of 10 or more.", P(tree, PAL))
assert len(MECHS) == 50 and len({m["name"] for m in MECHS}) == 50
