"""THE LONG RECORD: 50 ways to run the live panel from what the books did on EARLIER sessions (s.past).
Words used in the rules:
  the pair        Pullback (apex_edge) first, then Opening range (spot_orb45), each with its own exit
  regular book    traded on at least half of the earlier sessions, at most 8 trades a day
  day score       average day result, each day limited to +/-30 %, minus 5 points times the share of losing days
  good list       the ten regular books with the best positive day score, one per family of look-alike books
  third seat      the best such regular book outside the pair's two families, taken only when the pair has no signal at that second
Until enough earlier sessions exist (6, or 3 where the rule says so) every rule trades the plain pair."""
import numpy as np
from itertools import combinations
A = np.array; PAIR = ["apex_edge", "spot_orb45"]
_memo = {}
def memo(fn):                                                               # same past -> same answer, inside one process
    def g(past, *a):
        k = (fn.__name__, len(past), past[0][0], past[-1][0], a)
        if k not in _memo: _memo[k] = fn(past, *a)
        return _memo[k]
    return g
def kind(f): return "x" if f["expiry"] else "e" if f["eve"] else "n"
def fam(b):
    if "c20_" in b: return "c20"
    for p in ("t28", "lvl", "edge", "apex", "spot_orb", "spot_pb", "spot_dc", "spot_dual", "spot_ft", "m1", "m2", "gap", "fade", "s01", "n01", "n02", "n06", "p0", "thr"):
        if b.startswith(p): return {"edge": "apex", "t28": "lvl", "m1": "m2"}.get(p, p)
    return b
@memo
def days(past):
    o = {}
    for d, f, S in past:
        for b, r in S.items(): o.setdefault(b, []).append(sum(r))
    return o
@memo
def trades(past):
    o = {}
    for d, f, S in past:
        for b, r in S.items(): o.setdefault(b, []).extend(r)
    return o
@memo
def pool(past, quiet=8):
    D, T = days(past), trades(past); return [b for b in D if len(D[b]) >= max(3, .5 * len(past)) and len(T[b]) / len(D[b]) <= quiet]
def cand(p, q=8): return [b for b in pool(p, q) if b not in PAIR]
def cap(x): return float(np.mean(np.clip(x, -30, 30)) - 5 * np.mean(A(x) < 0))
def top(sc, k, fams=True, floor=0):
    out = []; F = set()
    for b in sorted(sc, key=lambda b: (-sc[b], b)):
        if floor is not None and sc[b] <= floor: break
        if fams and fam(b) in F: continue
        out.append(b); F.add(fam(b))
        if len(out) == k: break
    return out
def plus(sc, k): return PAIR + top({b: v for b, v in sc.items() if fam(b) not in ("apex", "spot_orb")}, k)
@memo
def good(p, n=10): D = days(p); return top({b: cap(D[b]) for b in pool(p)}, n)
@memo
def bad(p, n=15): T = trades(p); return frozenset(sorted(T, key=lambda b: (np.sum(T[b]), b))[:n])
@memo
def third(p): D = days(p); return plus({b: cap(D[b]) for b in cand(p)}, 1)
def bysess(p, b, none=None): return [sum(S[b]) if b in S else none for d, f, S in p]
def ptr(p): return [[r for b in PAIR for r in S.get(b, [])] for d, f, S in p]
def pday(p): return [sum(R) for R in ptr(p)]
def goal(t): return np.minimum(t, 30).sum() - 5 * (t < 0).sum()

class Panel:
    """seats(past, facts) -> ordered books; info(past, facts) -> what the gate needs; gate may refuse a signal; stop may end the day."""
    def __init__(z, seats=None, info=None, gate=None, stop=None, warm=6):
        z.f, z.g, z.gate, z.stop, z.warm = seats or (lambda p, f: PAIR), info, gate, stop, warm; z.day = None
    def morning(z, s):
        z.cold = len(s.past) < z.warm; z.seats = PAIR if z.cold else z.f(s.past, s.facts); z.info = None if z.cold or not z.g else z.g(s.past, s.facts)
    def __call__(z, s):
        if z.day != s.day: z.day = s.day; z.morning(s)
        if not z.cold and z.stop and z.stop(s, z.info): return None
        for b in z.seats:
            for k, x in enumerate(s.sigs):
                if x.book == b and (z.cold or not z.gate or z.gate(s, x, z.info)): return k, "own"
class Mem(Panel):
    """also remembers each earlier day's finished trades with their times and sides, as seen in s.done"""
    def __init__(z, build, gate): super().__init__(gate=gate); z.build = build; z.H = []; z.last = None
    def morning(z, s):
        if z.last: z.H.append(z.last)
        super().morning(s)
        if not z.cold: z.info = z.build(z.H, s)
    def __call__(z, s): r = super().__call__(s); z.last = s.done; return r
MECHS = []
def add(name, how, *a, cls=Panel, **k): MECHS.append(dict(name=name, how=how, make=lambda: cls(*a, **k)))

# ---------------------------------------------------------------- A. a third seat, or the whole panel, chosen from the record
def by(g, k, core=True, q=8):
    def f(p, fa): D = days(p); sc = {b: g(D[b]) for b in (cand(p, q) if core else pool(p, q))}; return plus(sc, k) if core else top(sc, k) or PAIR
    return f
add("best day score joins", "The pair plus the third seat: each morning the regular book with the best day score.", lambda p, f: third(p))
add("most days won joins", "The pair plus the regular book that won the largest share of its earlier days (over half).", by(lambda x: np.mean(A(x) > 0) - .5 + np.mean(x) / 1e4, 1))
add("best middle day joins", "The pair plus the two regular books whose middle (median) day is best.", by(np.median, 2))
add("fading memory joins", "The pair plus the regular book with the best average day where each older day counts one fifth less than the next newer one.", by(lambda x: np.average(np.clip(x, -30, 30), weights=.8 ** np.arange(len(x))[::-1]), 1))
def two(p, f): a, b = days(p[-5:]), days(p); B = top({x: cap(b[x]) for x in cand(p)}, 25, False); return plus({x: cap(a[x]) for x in B if x in a}, 1)
add("good lately and good overall", "The pair plus the book with the best day score over the last five sessions among the 25 best over the whole record.", two)
add("steadiest two", "The panel is the two steadiest regular books (smallest day-to-day swing) among those that made money and won at least half their days.", by(lambda x: 200 - np.std(x) if np.mean(x) > 0 and np.mean(A(x) > 0) >= .5 else -1, 2, False))
def mild(p, f): T = trades(p); return top({b: 100 + min(T[b]) for b in pool(p) if np.mean(T[b]) > 0}, 2) or PAIR
add("mildest worst trade", "The panel is the two money-making regular books whose single worst trade was the smallest.", mild)
def trw(p, f): T = trades(p); return plus({b: (np.sum(A(T[b]) > 0) + 5) / (len(T[b]) + 10) - .5 for b in pool(p, 12) if b not in PAIR}, 1)
add("best trade win share joins", "The pair plus the book (up to 12 trades a day) with the best share of winning trades, pulled towards half when it has few trades.", trw)
def elo(p, f):
    E = {}
    for d, ff, S in p:
        v = {b: sum(r) for b, r in S.items()}; q = sorted(v, key=lambda b: (v[b], b)); m = np.mean([E.get(b, 1500) for b in q])
        for i, b in enumerate(q): e = E.get(b, 1500); E[b] = e + 40 * (i / max(1, len(q) - 1) - 1 / (1 + 10 ** ((m - e) / 400)))
    return plus({b: E[b] - 1500 for b in cand(p)}, 1)
add("chess rating joins", "Every day all books play each other as in chess ratings (higher day result beats lower); the best-rated regular book joins the pair.", elo)
def borda(p, f):
    D, T, B = days(p), trades(p), pool(p); s = {b: 0 for b in B}
    for g in (lambda b: np.mean(D[b]), lambda b: np.mean(A(D[b]) > 0), lambda b: min(D[b]), lambda b: np.median(D[b]), lambda b: np.mean(A(T[b]) > 0)):
        for i, b in enumerate(sorted(B, key=lambda b: (g(b), b))): s[b] += i
    return plus({b: s[b] for b in B if b not in PAIR}, 1)
add("five-list ranking joins", "Regular books are ranked on five lists (average, days won, worst day, middle day, trade win share); the best rank total joins the pair.", borda)
def fame(p, f):
    D = days(p); inn = {}
    for b in pool(p):
        st = False
        for i in range(5, len(D[b]) + 1): w = np.mean(A(D[b][:i][-8:]) > 0); st = w >= .7 or (st and w >= .5)
        if st: inn[b] = np.mean(A(D[b]) > 0)
    return top(inn, 3) or PAIR
add("hall of fame", "A book enters the hall when it won 70 % of its last eight days and leaves only below 50 %; the panel is the best three members by days won, or the pair if the hall is empty.", fame)
def cover(p, f):
    B = pool(p); X = {b: bysess(p, b) for b in B}; W = {b: {i for i, x in enumerate(X[b]) if x and x > 0} for b in B}; L = {b: {i for i, x in enumerate(X[b]) if x and x < 0} for b in B}; got = set(); out = []
    while B and len(out) < 3:
        n = lambda b: len(W[b] - got) - len(L[b] - got); b = max(sorted(B), key=n)
        if n(b) <= 0: break
        out.append(b); got |= W[b]; B = [c for c in B if fam(c) != fam(b)]
    return out or PAIR
add("cover every day", "Pick up to three books one by one, each time the one that won most of the earlier days not yet won by those already picked.", cover)
def rep(p, f):
    B = [b for b in good(p, 12) if b not in PAIR]; V = lambda b: A(bysess(p, b, 0), float); base = sum(V(b) for b in PAIR); g = {b: goal(base + V(b)) for b in B}
    b = max(B, key=lambda b: g[b]) if B else None; return PAIR + [b] if b and g[b] > goal(base) else PAIR
add("third seat that would have helped", "Add to the pair the one book whose earlier days, added to the pair's, would have given the best total with days capped at +30 % and 5 points off per losing day; nobody if none helps.", rep)
def dip(p, f): D = days(p); return plus({b: cap(D[b]) for b in cand(p) if D[b][-1] < 0 and np.mean(A(D[b]) > 0) >= .5}, 1)
add("good book after a bad day", "The pair plus the best day-score book that wins at least half its days but lost on its latest one.", dip)
def cor(sg):
    def f(p, fa):
        x = np.clip(A(pday(p), float), -30, 30); sc = {}
        for b in cand(p):
            y = A(bysess(p, b, 0), float)
            if y.sum() > 0 and y.std() > 0 and x.std() > 0: sc[b] = 1.01 + sg * np.corrcoef(x, np.clip(y, -30, 30))[0, 1]
        return plus(sc, 1)
    return f
add("least like the pair joins", "The pair plus the money-making regular book whose days went least together with the pair's days.", cor(-1))
add("most like the pair joins", "The pair plus the money-making regular book whose days went most together with the pair's days.", cor(1))
def compl(p, f):
    L = [i for i, x in enumerate(pday(p)) if x <= 0]; return plus({b: cap([x for x in (bysess(p, b)[i] for i in L) if x is not None] or [-9]) for b in cand(p)}, 1)
add("good on the pair's bad days", "The pair plus the regular book with the best day score counted only on days the pair did not win.", compl)
def same(key):
    def f(p, fa):
        q = [x for x in p if key(x[1]) == key(fa)]
        if len(q) < 2: return PAIR
        D = days(q); return plus({b: cap(D[b]) for b in cand(p) if len(D.get(b, [])) >= 2}, 1)
    return f
add("same weekday specialist", "The pair plus the book with the best day score on earlier days of the same weekday (two or more).", same(lambda f: ("w", f["weekday"])))
add("expiry, eve or plain specialist", "The pair plus the book with the best day score on earlier days of the same kind: expiry day, its eve, or a plain day.", same(kind))
add("same opening gap specialist", "The pair plus the book with the best day score on earlier days that opened alike: gap up over 50 points, down over 50, or neither.", same(lambda f: 0 if f.get("gap") is None else int(np.sign(f["gap"]) * (abs(f["gap"]) > 50))))
def share(S): return np.mean([r > 0 for v in S.values() for r in v])
def aft(p, f):
    w = [share(S) for d, ff, S in p]; m = np.median(w); q = [p[i + 1] for i in range(len(p) - 1) if (w[i] >= m) == (w[-1] >= m)]
    if not q: return PAIR
    D = days(q); return plus({b: cap(D[b]) for b in cand(p) if len(D.get(b, [])) >= 2}, 1)
add("day-after specialist", "Yesterday is called good or bad by the share of winning trades over all books; the book with the best day score after such days joins the pair.", aft)
def league(p, f):
    T = list(PAIR)
    for i in range(8, len(p) + 1):
        D = days(p[i - 8:i]); sc = {b: np.sum(np.clip(D.get(b, [0]), -30, 30)) / 8 for b in set(pool(p[:i])) | set(T)}; lo = min(T, key=lambda b: sc[b]); C = sorted(b for b in sc if b != lo and fam(b) not in {fam(t) for t in T if t != lo})
        hi = max(C, key=lambda b: sc[b])
        if sc[hi] > sc[lo] + 5: T[T.index(lo)] = hi
    return T
add("league table", "Two seats, the pair to begin with; each day the weaker over eight sessions is relegated if an outsider did better by 5 points a day, and the outsider is promoted.", league)

# ---------------------------------------------------------------- B. the third seat, but only on a condition
def cond(c): return lambda s, x, i: x.book in PAIR or c(s, x)
T3 = lambda p, f: third(p)
add("reserve for a silent day", "The pair; if the account has no trade by 12:00 the third seat may give the day's first trade.", T3, gate=cond(lambda s, x: s.min >= 165 and not s.mine))
add("reserve when behind", "The pair; the third seat may trade only while the account's day is below zero.", T3, gate=cond(lambda s, x: s.pnl < 0))
add("reserve with a clean day", "The pair; the third seat may trade only after its own paper trades today exist and have all won.", T3, gate=cond(lambda s, x: (lambda r: r and min(r) > 0)([t.r for t in s.done if t.book == x.book])))
class Council(Panel):
    def __init__(z): super().__init__(lambda p, f: PAIR + [b for b in good(p, 15) if b not in PAIR], lambda p, f: set(good(p, 15)), z.ok)
    def ok(z, s, x, G): return x.book in PAIR or len({fam(o.book) for o in list(s.recent) + list(s.sigs) if o.book in G and o.rr == x.rr}) >= 4
add("council of four families", "The pair; besides it any of the 15 best day-score books may be taken when four different families of them signalled the same side within 15 minutes.", cls=Council)

# ---------------------------------------------------------------- C. the pair, rested by its record
def rest(p, f): D = days(p); return [b for b in PAIR if len(D.get(b, [])) < 2 or max(D[b][-2:]) > 0]
add("rest after two bad days", "Each book of the pair sits out while its last two trading days on paper were both losing, and returns after a winning paper day.", rest)
def restsub(p, f):
    G = [b for b in good(p, 6) if b not in PAIR]; k = rest(p, f); return [b if b in k else G.pop(0) for b in PAIR if b in k or G]
add("rest with a stand-in", "As resting after two bad days, but the best day-score book sits in for the rested one.", restsub)
def badwk(p, f): q = [R for (d, ff, S), R in zip(p, pday(p)) if ff["weekday"] == f["weekday"]]; return len(q) >= 2 and np.mean(q) <= 0
add("weak weekday, one trade", "The pair; on a weekday where it has lost on average (two or more earlier such days) only one trade is taken.", info=badwk, stop=lambda s, i: i and len(s.mine) >= 1)
def badkind(p, f): q = [R for (d, ff, S), R in zip(p, pday(p)) if kind(ff) == kind(f)]; return len(q) >= 2 and np.mean(q) <= 0
add("weak kind of day, one trade", "The pair; if it has lost on average on this kind of day (expiry, eve, plain) only one trade is taken.", info=badkind, stop=lambda s, i: i and len(s.mine) >= 1)
def goodday(p, f=None): w = [x for x in pday(p) if x > 0]; return np.median(w) if w else 99
add("stop at a usual good day", "The pair; no more buying once the day's profit reaches the middle size of the pair's earlier winning days.", info=goodday, stop=lambda s, i: s.pnl >= i)
def count(p, f): v = [len(R) for R in ptr(p) if sum(R) > 0]; return np.median(v) if v else 9
add("usual number of trades", "The pair; no more buying after as many trades as its middle winning day had.", info=count, stop=lambda s, i: len(s.mine) >= i)
def nth(p, f):
    o = {}
    for d, ff, S in p:
        for b in PAIR:
            for i, r in enumerate(S.get(b, [])): o.setdefault((b, min(i, 4)), []).append(r)
    return {k: np.sum(v) + 3 for k, v in o.items()}
add("record by trade number", "The pair; a book's first, second, third... signal of the day is taken only if that number has made money on earlier days (3 points of benefit of the doubt).", info=nth, gate=lambda s, x, I: I.get((x.book, min(sum(t.book == x.book for t in s.done), 4)), 1) > 0)
def aftr(p, f):
    o = {}
    for d, ff, S in p:
        for b in PAIR:
            R = S.get(b, [])
            for a, c in zip(R, R[1:]): o.setdefault((b, a > 0), []).append(c)
    return {k: np.mean(v) for k, v in o.items() if len(v) >= 3}
def aftg(s, x, I): q = [t for t in s.done if t.book == x.book]; return not q or I.get((x.book, q[-1].r > 0), 1) > 0
add("record after a win or a loss", "The pair; after a win (or a loss) today a book trades again only if its earlier trades after a win (or a loss) made money on average.", info=aftr, gate=aftg)

# ---------------------------------------------------------------- D. the pair, each signal checked by books chosen on their record
def lean(s, x, G): return sum(1 if o.rr == x.rr else -1 for o in s.recent if o.book in G)
def opposed(s, x, G): return any(o.book in G and o.rr != x.rr for o in s.live)
add("good list objects", "The pair; a signal is refused while any book of the good list holds an open paper trade on the other side. Starts after 3 sessions.", info=lambda p, f: set(good(p)), gate=lambda s, x, G: not opposed(s, x, G), warm=3)
add("one of the top five agrees", "The pair; a signal is taken only if one of the five best day-score books (other than the pair) signalled the same side within 15 minutes.", info=lambda p, f: set(good(p, 5)) - set(PAIR), gate=lambda s, x, G: any(o.book in G and o.rr == x.rr for o in list(s.recent) + list(s.sigs)))
def wts(p, f): T = trades(p); return {b: np.sum(T[b]) / (len(T[b]) + 20) for b in T if b not in PAIR}
add("vote weighted by record", "The pair; every book that signalled in the last 15 minutes votes for its side with its average earlier trade as the weight (losers count backwards); refused if the vote is against.", info=wts, gate=lambda s, x, I: sum(I.get(b, 0) * (1 if r == x.rr else -1) for b, r in {(o.book, o.rr) for o in s.recent}) >= 0)
add("losing crowd is with us", "The pair; the 15 books that lost most so far are watched, and a signal is refused if in the last 15 minutes they gave over four more signals on our side than on the other. Starts after 3 sessions.", info=lambda p, f: bad(p), gate=lambda s, x, G: lean(s, x, G) <= 4, warm=3)
def careful(p, f): return pday(p)[-1] < 0, set(good(p))
add("careful after a losing day", "The pair; on the day after it lost, a signal needs a good-list book on the same side within 15 minutes and none open on the other side.", info=careful, gate=lambda s, x, I: not I[0] or (any(o.book in I[1] and o.rr == x.rr for o in s.recent) and not opposed(s, x, I[1])))

# ---------------------------------------------------------------- E. the pair, checked by what was seen on earlier days at the same hour, side or company
def clock(H, s):
    G = set(good(s.past)); o = {}
    for D in H:
        for t in D:
            if t.book in G: o.setdefault(t.i // 3600, []).append(t.r)
    return {k: np.sum(v) + 2 for k, v in o.items() if len(v) >= 4}
add("record by hour", "The pair; no buying in an hour of the day in which the good list's earlier trades lost money in total.", clock, lambda s, x, I: I.get(s.min // 60, 1) > 0, cls=Mem)
def side(H, s):
    o = {"CE": 0, "PE": 0}
    for D in H[-10:]:
        for t in D:
            if t.book in PAIR: o[t.rr] += t.r
    return o
add("record by side", "The pair; calls (or puts) are refused while the pair's calls (or puts) of the last ten sessions lost money in total.", side, lambda s, x, I: I[x.rr] >= 0, cls=Mem)
def company(H, s):
    o = {}
    for D in H:
        for t in D:
            if t.book in PAIR:
                for b in {u.book for u in D if u.book not in PAIR and u.rr == t.rr and u.i <= t.i < u.o}: o.setdefault(b, []).append(t.r)
    return {b: np.sum(v) / (len(v) + 5) for b, v in o.items() if len(v) >= 4}
add("good and bad company", "The pair; each other book is marked by how the pair's trades did while it was open on the same side; a signal is refused if the marks of the books now open on its side add to less than zero.", company, lambda s, x, I: sum(I.get(b, 0) for b in {o.book for o in s.live if o.rr == x.rr}) >= 0, cls=Mem)

# ---------------------------------------------------------------- F. combinations of the above (8)
IV = lambda p, f: (set(good(p)), bad(p), goodday(p))
V = lambda s, x, i: not opposed(s, x, i[0]); K = lambda s, x, i: lean(s, x, i[1]) <= 4; G_ = lambda s, i: s.pnl >= i[2]
def late(q): return lambda s, x, i: q(s, x, i) if x.book in PAIR else s.min >= 165 and not s.mine
restlate = lambda p, f: rest(p, f) + [b for b in third(p) if b not in PAIR]
add("rest + objection", "Rest after two bad days, and refuse a signal while a good-list book is open on the other side. Starts after 3 sessions.", rest, IV, V, warm=3)
add("losing crowd + rest + usual good day", "Refuse when the losing crowd is with us by more than four signals, rest a book after two bad days, and stop at the usual good day. Starts after 3 sessions.", rest, IV, K, G_, warm=3)
add("rest + objection + usual good day", "Rest after two bad days, refuse while a good-list book is open on the other side, and stop at the usual good day. Starts after 3 sessions.", rest, IV, V, G_, warm=3)
add("rest + objection + good day + reserve", "The three together, and the third seat may give the first trade if the account is still silent at 12:00. Starts after 3 sessions.", restlate, IV, late(V), G_, warm=3)
add("objection + usual good day", "Refuse while a good-list book is open on the other side, and stop at the usual good day. Starts after 3 sessions.", None, IV, V, G_, warm=3)
add("losing crowd + rest", "Refuse when the losing crowd is with us by more than four signals, and rest a book after two bad days. Starts after 3 sessions.", rest, IV, K, warm=3)
add("losing crowd + usual good day", "Refuse when the losing crowd is with us by more than four signals, and stop at the usual good day. Starts after 3 sessions.", None, IV, K, G_, warm=3)
add("hall of fame + objection", "The hall-of-fame panel, each signal refused while a good-list book is open on the other side.", fame, IV, V)
