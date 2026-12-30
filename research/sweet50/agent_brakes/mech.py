"""Brakes and accelerators driven by the day's own account. The first 42 are one idea each, the last eight (C:) are combinations."""
PAIR = ("apex_edge", "spot_orb45"); LEAD = "c20_9s"
class A:
    def __init__(a, s):
        a.s = s; m = a.m = s.mine; a.n = len(m); a.pnl = s.pnl; a.min = s.min; a.w = sum(x.r > 0 for x in m); a.l = a.n - a.w
        c = p = 1.0; a.lost = 0.0
        for x in m: c *= 1 + x.r / 100; p = max(p, c); a.lost += min(x.r, 0)
        a.peak = 100 * (p - 1); a.dd = 100 * (1 - c / p); a.last = m[-1] if m else None
        a.since = (s.t - m[-1].o) / 60 if m else 999; a.ls = a.ws = 0
        for x in reversed(m):
            if x.r > 0: break
            a.ls += 1
        for x in reversed(m):
            if x.r <= 0: break
            a.ws += 1
        a.red = a.last is not None and a.last.r <= 0; a.green = a.last is not None and a.last.r > 0
        a.ll = next((x for x in reversed(m) if x.r <= 0), None)              # last losing trade
    def spot(a, sec):                                                       # index at a past second, complete minutes only
        k = min(sec // 60, len(a.s.spot)) - 1; return float(a.s.spot[k]) if k >= 0 else float("nan")
    def back(a, mins): return a.spot(a.s.t) - a.spot(max(a.s.t - 60 * mins, 60))
    def friends(a, rr, own=()): return len({x.book for x in a.s.recent if x.rr == rr} - set(own))
    def foes(a, rr): return len({x.book for x in a.s.recent if x.rr != rr})
    def paper(a, books, since=-1): return [x for x in a.s.done if x.book in books and x.i > since]
def sgn(rr): return 1 if rr == "CE" else -1
def G(ok=lambda a, x: True, panel=PAIR, ex="own"):
    def make():
        def p(s):
            a = A(s); P = panel(a) if callable(panel) else panel
            for b in P:
                for k, x in enumerate(s.sigs):
                    if x.book == b and ok(a, x): return k, (ex(a, x) if callable(ex) else ex)
        return p
    return make

TRIO = PAIR + (LEAD,)                                                       # the pair first, the Leader last
def lowest(a):
    c = 1.0; v = 0.0
    for m in a.m: c *= 1 + m.r / 100; v = min(v, 100 * (c - 1))
    return v
def straddle15(a):
    z = a.s.straddle
    if len(z) < 16: return 0
    v = float(z[-1] - z[-16]); return v if v == v else 0
def form(s): return [sum(sum(d[2].get(b, [])) for b in PAIR) for d in s.past]     # the pair's own paper sum, earlier sessions
def usual(a):
    v = sorted(form(a.s)); return max(8, v[int(len(v) * .6)]) if len(v) >= 5 else 15
def passed_one(a, x): return any(o.book == x.book and o.i > a.last.o for o in list(a.s.live) + a.paper((x.book,), a.last.o))
def behind15(a, x): return "sell +15" if a.pnl < 0 else "own"
def repair(a, x):
    if a.pnl >= 0: return "own"
    need = (1 / (1 + a.pnl / 100) - 1) * 100 + 3; return f"sell +{next((z for z in (5, 8, 10, 15, 20, 30) if z >= need), 30)}"
def chase(a, x): return f"sell +{next((z for z in (3, 5, 8, 10, 15, 20) if z >= 15 - a.pnl), 30)}"
def star(a):
    R = {}
    for t in a.s.done: R.setdefault(t.book, []).append(t.r)
    z = [(sum(v), b) for b, v in R.items() if len(v) >= 3 and sum(r > 0 for r in v) / len(v) >= .6 and b not in PAIR]
    return (max(z)[1],) if z else ()
def callup(a): return TRIO if a.pnl < 0 else PAIR
def swap(a): return tuple(LEAD if a.red and a.last.book == b else b for b in PAIR)
MECHS = []
def M(name, how, ok=lambda a, x: True, panel=PAIR, ex="own"): MECHS.append(dict(name=name, how=how, make=G(ok, panel, ex)))
P_ = "Live pair only; "; T_ = "Pullback, Opening range and the Leader (c20_9s) all day; "
# ---- a goal for the day
M("goal 15", T_ + "no new trade once the day is +15 % or better.", lambda a, x: a.pnl < 15, TRIO)
M("home at first green", T_ + "no new trade while the day is in profit by any amount.", lambda a, x: a.pnl <= 0, TRIO)
M("goal falls with the clock", P_ + "stop at +30 % before 10:15, +20 % before 11:15, +10 % before 13:00, +3 % after.", lambda a, x: a.pnl < (30 if a.min < 60 else 20 if a.min < 120 else 10 if a.min < 225 else 3))
M("goal falls with each loss", T_ + "stop at +20 %, and 5 points less for every losing trade so far, never under +1 %.", lambda a, x: a.pnl < max(20 - 5 * a.l, 1), TRIO)
M("goal falls with each trade", T_ + "stop at +25 % for the first two trades, then +20, +15, +10, +5, +3 % as trades add up.", lambda a, x: a.pnl < (25, 25, 20, 15, 10, 5, 3)[min(a.n, 6)], TRIO)
M("goal from yesterday", T_ + "stop at +10 % if the pair's paper trades lost yesterday, at +25 % if they won.", lambda a, x: a.pnl < (10 if (form(a.s) or [0])[-1] < 0 else 25), TRIO)
M("goal is a usual good day", T_ + "stop once the day reaches the pair's own better-than-middle paper day so far (six days in ten were lower), at least +8 %, +15 % in the first week.", lambda a, x: a.pnl < usual(a), TRIO)
M("goal from the first trade", T_ + "stop at +20 % if the first trade won, at +5 % if it lost.", lambda a, x: a.pnl < (20 if a.n and a.m[0].r > 0 else 5), TRIO)
M("goal by nearness to expiry", T_ + "stop at +10 % on expiry day, +15 % the day before, +20 % other days.", lambda a, x: a.pnl < (10 if a.s.facts["expiry"] else 15 if a.s.facts["eve"] else 20), TRIO)
M("goal after a comeback", T_ + "a day that has been red stops at +8 %, a day never red stops at +20 %.", lambda a, x: a.pnl < (8 if lowest(a) < 0 else 20), TRIO)
# ---- counting
M("two wins and done", T_ + "stop after two winning trades.", lambda a, x: a.w < 2, TRIO)
M("more wins than losses", T_ + "stop as soon as winning trades outnumber losing ones.", lambda a, x: a.w <= a.l, TRIO)
M("four trades a day", T_ + "at most four trades.", lambda a, x: a.n < 4, TRIO)
M("one win per half day", P_ + "one winning trade before noon and one after, then stop for that half.", lambda a, x: not any(m.r > 0 and (m.o // 60 < 165) == (a.min < 165) for m in a.m))
M("one big win", T_ + "stop after any single trade of +15 % or more.", lambda a, x: not any(m.r >= 15 for m in a.m), TRIO)
M("one quick win", T_ + "stop after any winning trade that took under 15 minutes.", lambda a, x: not any(m.r > 0 and m.o - m.i < 900 for m in a.m), TRIO)
# ---- rests and second chances
M("half hour off after a win", P_ + "no trade for 30 minutes after a winning trade.", lambda a, x: not a.green or a.since >= 30)
M("rest as long as the win was big", P_ + "after a winning trade rest 2 minutes for every 1 % it made.", lambda a, x: not a.green or a.since >= 2 * a.last.r)
M("quarter hour off after a loss", T_ + "no trade for 15 minutes after a losing trade.", lambda a, x: not a.red or a.since >= 15, TRIO)
M("let one signal pass after a win", P_ + "after a winning trade a book's next signal is skipped, the one after is taken.", lambda a, x: not a.green or passed_one(a, x))
M("wait for a paper loss", P_ + "after a winning trade stay out until one of the pair's paper trades, started since, has lost.", lambda a, x: not a.green or any(t.r <= 0 for t in a.paper(PAIR, a.last.o)))
M("after a win only the other side", P_ + "after a winning call only a put may follow, after a winning put only a call.", lambda a, x: not a.green or x.rr != a.last.rr)
M("after a win only fresh ground", P_ + "after a winning trade the same side is allowed only if the index has gone further that way since the exit.", lambda a, x: not a.green or x.rr != a.last.rr or sgn(x.rr) * (a.spot(a.s.t) - a.spot(a.last.o)) > 0)
M("after a win against the crowd", P_ + "after a winning trade the next needs no more paper books on its side than against it in the last 15 minutes.", lambda a, x: not a.green or a.friends(x.rr) < a.foes(x.rr) + 1)
M("after a win options must be getting dearer", P_ + "after a winning trade the next needs the straddle higher than 15 minutes ago.", lambda a, x: not a.green or straddle15(a) > 0)
M("after a win the other book", P_ + "after a winning trade only the other book of the pair may trade next.", lambda a, x: not a.green or x.book != a.last.book)
M("after a loss with the crowd", T_ + "after a losing trade the next needs more paper books on its side than against it in the last 15 minutes.", lambda a, x: not a.red or a.friends(x.rr) > a.foes(x.rr), TRIO)
# ---- protecting a won day
M("keep two thirds of the best", T_ + "once the day has been +15 % or better, stop when it falls under two thirds of its best.", lambda a, x: a.peak < 15 or a.pnl >= a.peak * 2 / 3, TRIO)
M("a won day stays won", T_ + "once the day has been +10 %, trade only while it stands at +15 % or more, so that a normal loss still leaves about +5 %.", lambda a, x: a.peak < 10 or a.pnl >= 15, TRIO)
M("red or cushioned", T_ + "trade when the day is not in profit, or when it is +11 % or more, so one normal loss cannot turn it red; between the two, sit.", lambda a, x: a.pnl <= 0 or a.pnl >= 11, TRIO)
M("ahead only with the day's move", P_ + "when the day is in profit take only trades in the direction the index has moved since the open.", lambda a, x: a.pnl <= 0 or sgn(x.rr) * (a.spot(a.s.t) - a.spot(60)) > 0)
# ---- the exit follows the account
M("behind: take 15", P_ + "when the day is negative sell the trade at +15 %, otherwise the book's own exit.", ex=behind15)
M("ahead: take 10", P_ + "when the day is over +5 % sell at +10 %, otherwise the book's own exit.", ex=lambda a, x: "sell +10" if a.pnl > 5 else "own")
M("ahead: 5 % stop", P_ + "when the day is over +5 % cut the trade at -5 %, otherwise the book's own exit.", ex=lambda a, x: "stop -5" if a.pnl > 5 else "own")
M("sell where the day gets to 15", T_ + "each trade is sold at the smallest target that brings the day to +15 %; stop there.", lambda a, x: a.pnl < 15, TRIO, chase)
M("repair trade", P_ + "when the day is negative sell at the smallest target that brings it back to about +3 %, otherwise the book's own exit.", ex=repair)
# ---- widening and narrowing the panel
M("Leader called up when behind", "The pair; the Leader may trade too only while the day is negative.", panel=callup)
M("Leader until +10", "The pair and the Leader until the day is +10 %, after that the pair alone.", panel=lambda a: TRIO if a.pnl < 10 else PAIR)
M("Leader until the first win", "The pair and the Leader until the account has one winning trade, after that the pair alone.", panel=lambda a: TRIO if a.w == 0 else PAIR)
M("Leader when idle", "The pair; the Leader may trade too when the account has been idle for 30 minutes.", panel=lambda a: TRIO if min(a.since, a.min) >= 30 else PAIR)
M("loser's seat to the Leader", "The pair; the book that has just lost gives its seat to the Leader until a trade wins or the other book loses.", panel=swap)
M("day's best paper book when behind", "The pair; while the day is negative the paper book with the most profit today (3+ trades, 60 %+ won) may trade too.", panel=lambda a: PAIR + star(a) if a.pnl < 0 else PAIR)
# ---- combinations (eight)
C_ = "The pair, with the Leader joining only while the day is negative; "
M("C: call-up, sell 15 behind, goal 20", C_ + "trades taken while negative are sold at +15 %; stop for the day at +20 %.", lambda a, x: a.pnl < 20, callup, behind15)
M("C: call-up, repair, goal 20", C_ + "trades taken while negative are sold at the smallest target that brings the day back to about +3 %; stop at +20 %.", lambda a, x: a.pnl < 20, callup, repair)
M("C: call-up, goal 15", C_ + "stop for the day at +15 %; all trades use the book's own exit.", lambda a, x: a.pnl < 15, callup)
M("C: call-up, goal falls with each loss", C_ + "stop at +20 % less 5 points for every losing trade, never under +1 %.", lambda a, x: a.pnl < max(20 - 5 * a.l, 1), callup)
M("C: call-up, sell 15 behind, red or cushioned", C_ + "trades taken while negative are sold at +15 %; in profit trade only at +11 % or more.", lambda a, x: a.pnl <= 0 or a.pnl >= 11, callup, behind15)
M("C: call-up, goal from last three days", C_ + "stop at +10 % if the pair's paper trades lost over the last three sessions together, otherwise at +20 %.", lambda a, x: a.pnl < (10 if sum(form(a.s)[-3:]) < 0 else 20), callup)
M("C: call-up, sell 15 behind, let one pass, goal 20", C_ + "trades taken while negative are sold at +15 %; in profit a book's first signal after a win is skipped; stop at +20 %.", lambda a, x: a.pnl < 20 and (a.pnl < 0 or not a.green or passed_one(a, x)), callup, behind15)
M("C: call-up, 20 by 13:00 then any profit", C_ + "trades taken while negative are sold at +15 %; stop at +20 % before 13:00, at any profit after.", lambda a, x: a.pnl < 20 and (a.min < 225 or a.pnl <= 0), callup, behind15)
