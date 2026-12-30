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
# ---- mechanisms
def seat(ok, who=LEAD, first=PAIR): return panel(*first, (who, ok, "own"))       # the live pair as it is, plus a third seat for the trend leader when ok
def mean(L, d=0.): L = list(L); return sum(L) / len(L) if L else d
def lastcall(v, b=LEAD):
    L = [y for y in v.s.done + v.s.live if y.book == b]
    return max(L, key=lambda y: y.i).rr if L else None
def lead_ok(v, x): return lastcall(v) in (None, x.rr)
def net(k): return lambda v, x: v.net(x.rr) >= k
def quiet(n=3, m=5): return lambda v, x: len(v.rf(opp(x.rr), m)) <= n
def rise(k, m=10): return lambda v, x: v.net(x.rr) >= v.netat(x.rr, m) + k
def AND(*g): return lambda v, x: all(q(v, x) for q in g)
def side45(v, x): w = lambda rr: mean((y.r > 0 for y in v.ended(rr, 45)), .5); return w(x.rr) >= w(opp(x.rr))
def nosplit(v, x): return not any(y.rr != x.rr for y in v.s.sigs)
def ballot(v, rr, keep):
    a = {fam(y.book) for y in v.s.live if y.rr == rr and keep(y)}; b = {fam(y.book) for y in v.s.live if y.rr != rr and keep(y)}
    return len(a) - len(b)
def famday(v):
    if not hasattr(v, "fd"):
        v.fd = defaultdict(float)
        for y in v.s.done: v.fd[fam(y.book)] += y.r
    return v.fd
_past = {}
def fampast(v):
    if v.s.day not in _past:
        A = defaultdict(list)
        for d, f, B in v.s.past:
            for b, r in B.items(): A[fam(b)] += r
        _past.clear(); _past[v.s.day] = {f: mean(r) for f, r in A.items() if len(r) >= 20}
    return _past[v.s.day]
JURY = ("pull", "break", "mom", "t28", "level", "thrust")
def jury(v, rr): return len(v.lf(rr) & set(JURY))
def moved(v, x, m=10):
    L = v.at(m); a = {fam(y.book) for y in L if y.rr != x.rr} - {fam(y.book) for y in L if y.rr == x.rr}
    return len(a & (v.lf(x.rr) - v.lf(opp(x.rr))))
def winfam(v, rr): return len({fam(y.book) for y in v.s.done if y.rr == rr and y.r > 5})
def learned(use):
    """Learns, day after day, how often two families stand on the same side. c(a, b) is that share, half when unknown."""
    def make():
        same = Counter(); tot = Counter(); seen = set()
        def p(s):
            v = V(s); A = {r: v.lf(r) for r in ("CE", "PE")}; r = None
            def c(a, b): k = tuple(sorted((a, b))); return (same[k] + 2) / (tot[k] + 4)
            for who, ok in ((APEX, None), (ORB, None), (LEAD, use)):
                for k, x in enumerate(s.sigs):
                    if r is None and x.book == who and (ok is None or ok(x, A, c)): r = (k, "own")
            if (s.day, s.t // 600) not in seen:
                seen.add((s.day, s.t // 600)); fs = sorted(A["CE"] | A["PE"])
                for i, a in enumerate(fs):
                    for b in fs[i + 1:]:
                        sa = {q for q in A if a in A[q]}; sb = {q for q in A if b in A[q]}
                        if len(sa) == len(sb) == 1: tot[(a, b)] += 1; same[(a, b)] += sa == sb
            return r
        return p
    return make
def surprise(x, A, c): return sum(1 - c("c20", f) for f in sorted(A[x.rr] - {"c20"})) - sum(c("c20", f) for f in sorted(A[opp(x.rr)] - {"c20"})) > 1
def voices(F, c): F = sorted(F); return len(F) ** 2 / sum(1 if a == b else max(0, 2 * c(a, b) - 1) for a in F for b in F) if F else 0
def rivals(x, A, c): F = sorted(A[x.rr] - {"c20"}); return any(c(a, b) < .5 for i, a in enumerate(F) for b in F[i + 1:])
def clusters(mn):
    """Families found from the data instead of the names: books that fired in the same second at least half the time on earlier days are one family."""
    def make():
        par = {}; co = Counter(); n = Counter(); day = [None]
        def p(s):
            v = V(s); g = lambda b: par.get(b, b)
            if day[0] != s.day:
                day[0] = s.day; par.clear(); B = sorted(n); par.update({a: a for a in B})
                for (a, b), c in sorted(co.items(), key=lambda z: (-z[1], z[0])):
                    if n[a] >= 5 and n[b] >= 5 and c >= .5 * min(n[a], n[b]) and par[a] != par[b]:
                        old, new = par[b], par[a]
                        for q in B:
                            if par[q] == old: par[q] = new
            bk = sorted({x.book for x in s.sigs})
            for i, a in enumerate(bk):
                n[a] += 1
                for b in bk[i + 1:]: co[(a, b)] += 1
            for who in (APEX, ORB, LEAD):
                for j, x in enumerate(s.sigs):
                    if x.book == who and (who != LEAD or len({g(y.book) for y in v.lv(x.rr)}) - len({g(y.book) for y in v.lv(opp(x.rr))}) >= mn): return j, "own"
        return p
    return make
def scorecard():
    st = {}
    def p(s):
        v = V(s); r = None
        if st.get("day") != s.day: st.update(day=s.day, open=[], won=[])
        for q in st["open"][:]:
            for y in s.done:
                if (y.book, y.i) == q: st["won"].append(y.r > 0); st["open"].remove(q); break
        for who in (APEX, ORB, LEAD):
            for k, x in enumerate(s.sigs):
                if x.book != who: continue
                if who != LEAD: r = r or (k, "own")
                elif v.net(x.rr) >= 2:
                    w = st["won"][-4:]; st["open"].append((LEAD, s.t))
                    if len(w) < 2 or mean(w) >= .5: r = r or (k, "own")
        return r
    return p
def trusted():
    w = defaultdict(list); wait = []
    def p(s):
        v = V(s); r = None
        for q in wait[:]:
            if q[0] != s.day: wait.remove(q); continue
            for y in s.done:
                if y.book == LEAD and y.i == q[1]:
                    for f, g in q[2]: w[f].append(g * max(-15, min(30, y.r)))
                    wait.remove(q); break
        for who in (APEX, ORB, LEAD):
            for k, x in enumerate(s.sigs):
                if x.book != who: continue
                if who != LEAD: r = r or (k, "own"); continue
                a, b = v.lf(x.rr), v.lf(opp(x.rr)); L = sorted([(f, 1) for f in a - b] + [(f, -1) for f in b - a]); wait.append((s.day, s.t, L))
                if sum(g * (sum(w[f]) + 10) / (len(w[f]) + 10) for f, g in L) > 0: r = r or (k, "own")
        return r
    return p
def delayed():
    arm = {}
    def p(s):
        v = V(s)
        if arm.get("day") != s.day: arm.clear(); arm["day"] = s.day
        for w in (APEX, ORB):
            for k, x in enumerate(s.sigs):
                if x.book == w:
                    if v.net(x.rr) >= 0: return k, "own"
                    arm[x.rr] = s.t
        for k, x in enumerate(s.sigs):
            if s.t - arm.get(x.rr, -9e9) <= 600 and fam(x.book) in ("pull", "break", "c20", "t28", "level") and v.net(x.rr) >= 0: arm.pop(x.rr); return k, "own"
    return p
P0 = "The live pair as today, plus a third seat: the trend leader c20_9s may trade only "
# A. the pair, with other books allowed to refuse it
add("pair, trend leader's last call agrees", "Take a pair signal only if the last signal of the trend leader c20_9s today was on the same side, or it has not signalled yet.", panel(*both(lead_ok)))
add("pair, no trend family open against", "Refuse a pair signal while any book of the c20 trend family holds a trade on the other side.", panel(*both(lambda v, x: "c20" not in v.lf(opp(x.rr)))))
add("pair, on the side that is winning", "Take a pair signal only if paper trades on its side that finished in the last 45 minutes won at least as often as those on the other side.", panel(*both(side45)))
add("pair, no contradiction this second", "Refuse a pair signal if any paper book signals the other side in the very same second.", panel(*both(nosplit)))
add("pair, reversal books not against", "Refuse a pair signal while a reversal (fade) book holds a trade on the other side.", panel(*both(lambda v, x: not v.lf(opp(x.rr)) & {"fade", "fswitch"})))
add("pair, without the chooser books", "Refuse a pair signal when the p0 chooser books already hold its side; they tend to arrive late.", panel(*both(lambda v, x: "chooser" not in v.lf(x.rr))))
add("Pullback against the busy crowd", "Take Pullback only when the busy minute-by-minute books made no more signals on its side than on the other in the last 15 minutes; Opening range as today.", panel((APEX, lambda v, x: v.crowd(x.rr) <= 0, "own"), (ORB, None, "own")))
add("pair, veto by four families", "Refuse a pair signal when the families holding the other side outnumber those holding its side by four or more.", panel(*both(net(-3))))
add("pair, weak support sells sooner", "Take every pair signal; if no more families hold its side than the other, sell at +15 %, otherwise use the book's own exit.", panel(*both(None, lambda v, x: "own" if v.net(x.rr) >= 1 else "sell +15")))
add("pair, needs an echo", "Take a pair signal only if at least one other family signals the same side in the same second.", panel(*both(lambda v, x: len(v.now(x.rr)) >= 2)))
add("pair, wait for support", "If fewer families hold the pair's side than the other, wait up to 10 minutes for a pullback, breakout, trend or level book to signal that side with support level, then enter with it.", delayed)
add("Pullback family against the crowd", "Any book of the pullback family may trade when the busy books lean the other way over 15 minutes; Opening range as today.", panel((inf("pull"), lambda v, x: v.crowd(x.rr) <= -1, "own"), (ORB, None, "own")))
add("pair, not when the room is full", "Refuse a pair signal when six or more families already hold its side.", panel(*both(lambda v, x: len(v.lf(x.rr)) < 6)))
add("pair, after the other side gave up", "Take a pair signal only if at least three families lost on the other side in the last 10 minutes.", panel(*both(lambda v, x: len({fam(y.book) for y in v.ended(opp(x.rr), 10) if y.r <= 0}) >= 3)))
add("pair, side with more winning families", "Take a pair signal only if at least as many families have made a win above 5 % on its side today as on the other side.", panel(*both(lambda v, x: winfam(v, x.rr) >= winfam(v, opp(x.rr)))))
# B. the pair untouched, plus a third seat opened by agreement
add("seat: three-family majority", P0 + "when the families holding its side outnumber the other side by three or more.", seat(net(3)))
add("seat: other side has gone quiet", P0 + "when at most three families signalled the other side in the last 5 minutes.", seat(quiet()))
add("seat: support is growing", P0 + "when its majority of families is at least three larger than it was 10 minutes ago.", seat(rise(3)))
add("seat: majority changed sides", P0 + "when most families hold its side now but held the other side 20 minutes ago.", seat(lambda v, x: v.net(x.rr) > 0 and v.netat(x.rr, 20) < 0))
add("seat: only past earners vote", P0 + "when, counting only families with a positive average on earlier days, its side leads by two.", seat(lambda v, x: ballot(v, x.rr, lambda y: fampast(v).get(fam(y.book), 0) > 0) >= 2))
add("seat: only today's earners vote", P0 + "when, counting only families in profit so far today, its side leads by two.", seat(lambda v, x: ballot(v, x.rr, lambda y: famday(v)[fam(y.book)] > 0) >= 2))
add("seat: losing families not with it", P0 + "when families with a negative average on earlier days do not lean to its side.", seat(lambda v, x: ballot(v, x.rr, lambda y: fampast(v).get(fam(y.book), 0) < 0) <= 0))
add("seat: jury of six families", P0 + "when, among pullback, breakout, momentum, thrust, t28 and level families, its side leads by two.", seat(lambda v, x: jury(v, x.rr) - jury(v, opp(x.rr)) >= 2))
add("seat: survivors vote", P0 + "when, counting only trades held 10 minutes or longer, more families hold its side.", seat(lambda v, x: ballot(v, x.rr, lambda y: y.i <= v.s.t - 600) >= 1))
add("seat: the bar rises after a loss", P0 + "with a majority of three families, one more for every trade this seat has lost today.", seat(lambda v, x: v.net(x.rr) >= 3 + sum(m.book == LEAD and m.r <= 0 for m in v.s.mine)))
add("seat: three trades in four", P0 + "when at least three quarters of all open paper trades, copies included, are on its side.", seat(lambda v, x: len(v.lv(x.rr)) >= 3 * max(1, len(v.lv(opp(x.rr))))))
add("seat: option-price book is with it", P0 + "while the option-price book spot_ft_prem10 holds a trade on its side.", seat(lambda v, x: "spot_ft_prem10" in v.lf(x.rr)))
add("seat: channel breakout is with it", P0 + "while a channel-breakout (dc12) book holds a trade on its side.", seat(lambda v, x: "dc12" in v.lf(x.rr)))
add("seat: momentum is with it", P0 + "while a momentum or thrust book, which are rarely in a trade, holds its side.", seat(lambda v, x: bool(v.lf(x.rr) & {"mom", "thrust"})))
add("seat: late joiner", P0 + "when its own family has been silent on that side for 15 minutes and seven other families have already signalled it.", seat(lambda v, x: "c20" not in v.rf(x.rr) and len(v.rf(x.rr)) >= 7))
add("seat: twelve sisters at once", P0 + "when at least twelve books of its own family signal in the same second.", seat(lambda v, x: sum(fam(y.book) == "c20" and y.rr == x.rr for y in v.s.sigs) >= 12))
add("seat: independent voices", P0 + "when its side leads by two after families that usually move together are counted as less than one each.", learned(lambda x, A, c: voices(A[x.rr], c) - voices(A[opp(x.rr)], c) >= 2))
add("seat: surprising support counts more", P0 + "when votes weighted by how rarely each family sides with it add up to more than one, less the usual friends who oppose.", learned(surprise))
add("seat: two rivals agree", P0 + "when two families that usually disagree with each other both hold its side.", learned(rivals))
add("seat: families found from the data", P0 + "with a majority of three families, where families are learned from which books fired together on earlier days, not from names.", clusters(3))
add("seat: burst of agreement", P0 + "when two more families signalled its side than the other in the last 2 minutes.", seat(lambda v, x: len(v.rf(x.rr, 2)) - len(v.rf(opp(x.rr), 2)) >= 2))
add("seat: is agreement working today", P0 + "with a majority of two families, and only while at least half of its last four such signals today, taken or not, were winners.", scorecard)
add("seat: trusted witnesses", P0 + "when the families with it, each weighted by how its past signals turned out when they were with it, outweigh those against.", trusted)
add("seat: two keys, breakout and trend", P0 + "when a breakout book signalled the same side in the last 5 minutes.", seat(lambda v, x: "break" in v.rf(x.rr, 5)))
add("seat: signals of 15 minutes", P0 + "when two more families signalled its side than the other in the last 15 minutes, open trades ignored.", seat(lambda v, x: len(v.rf(x.rr)) - len(v.rf(opp(x.rr))) >= 2))
add("seat: steady majority", P0 + "when its side leads by two families now and also led by two 5 minutes ago.", seat(lambda v, x: v.net(x.rr) >= 2 and v.netat(x.rr, 5) >= 2))
add("seat: exactly one dissenter", P0 + "when exactly one family holds the other side.", seat(lambda v, x: len(v.lf(opp(x.rr))) == 1))
add("seat: a full house", P0 + "when at least six different families are in a trade, on either side.", seat(lambda v, x: len(v.lf("CE") | v.lf("PE")) >= 6))
add("seat: families that changed sides", P0 + "when at least one family that held only the other side 10 minutes ago now holds only its side.", seat(lambda v, x: moved(v, x) >= 1))
# C. combinations of the above
Q3 = AND(quiet(), rise(3))
add("quiet and growing", P0 + "when the other side has gone quiet (three families or fewer in 5 minutes) and its majority has grown by two families in 10 minutes.", seat(AND(quiet(), rise(2))))
add("trend leader both ways", "A pair signal needs the trend leader's last call not to be against it. The trend leader itself trades when the other side has gone quiet (three families or fewer in 5 minutes) and its majority has grown by three families in 10 minutes.", seat(Q3, first=both(lead_ok)))
add("trend leader both ways, winning side", "As 'trend leader both ways', and a pair signal must also be on the side whose finished paper trades won at least as often over the last 45 minutes.", seat(Q3, first=both(AND(lead_ok, side45))))
add("trend leader both ways, no contradiction", "As 'trend leader both ways', and a pair signal is refused if any book signals the other side in the same second.", seat(Q3, first=both(AND(lead_ok, nosplit))))
add("trend leader agrees, ten quiet minutes", "A pair signal needs the trend leader's last call not to be against it; the trend leader trades when at most three families signalled the other side in the last 10 minutes.", seat(quiet(3, 10), first=both(lead_ok)))
add("trend leader agrees, majority of three", "A pair signal needs the trend leader's last call not to be against it; the trend leader trades with a majority of three families.", seat(net(3), first=both(lead_ok)))
