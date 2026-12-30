"""SELLING. The buying side is fixed: Pullback (apex_edge) first, then Opening range (spot_orb45), every signal taken when flat.
Each mechanism only chooses HOW the trade will be sold, from what is known at the second of buying. 'Normal' = the book's own exit with a -10 % stop."""
import numpy as np
PAIR = ("apex_edge", "spot_orb45")
OWN = 'own'; N = 'stop -10'; S5 = 'stop -5'; T5 = 'sell +5, stop -10'; T8 = 'sell +8, stop -10'; T10 = 'sell +10, stop -10'; T15 = 'sell +15, stop -10'
K5 = 'after +5 keep +1'; K10 = 'after +10 keep +3'; W10 = 'wait for +10, stop -30'; W0 = 'wait for +10, no stop'
M = []
def add(name, how, fn, books=PAIR):
    def make():
        st = {}
        def p(s):
            for b in books:
                for k, x in enumerate(s.sigs):
                    if x.book == b: return k, fn(s, x, st)
        return p
    M.append(dict(name=name, how=how, make=make))
def when(name, how, cond, e, base=N, books=PAIR): add(name, how, lambda s, x, st: e if cond(s, x) else base, books)
def first(*rules):                                                       # the first rule with an answer decides, else normal
    def f(s, x, st):
        for r in rules:
            e = r(s, x)
            if e: return e
        return N
    return f
def g(x, k, d): v = x.f.get(k); return d if v is None else v
def ok(a): return a[np.isfinite(a)]
def cover(s, x, m=1):                                                    # day below zero: the smallest target that lifts the day to +m %
    if s.pnl >= 0: return None
    for t, e in ((5, T5), (8, T8), (10, T10), (15, T15)):
        if (1 + s.pnl / 100) * (1 + t / 100) >= 1 + m / 100: return e
def green(s, x): return T8 if s.pnl >= 5 else None
def expiry(s, x): return W0 if s.facts['expiry'] else None
def weak(s, x): return S5 if abs(g(x, 'mv300', 20)) < 15 else None
def clock(s, x): return None if s.min < 60 else K10 if s.min < 200 else T15
def last(s, b, n):                                                       # the book's last n results of earlier sessions
    v = []
    for _, _, B in reversed(s.past):
        v = B.get(b, []) + v
        if len(v) >= n: break
    return v[-n:] if len(v) >= n else None
def paper(s, sec=3600): return [t.r for t in s.done if t.o >= s.t - sec]
# ---- the account's own day
when("quick sale once the day is 5 % up", "When the account is already +5 % or more on the day, sell the next trades at +8 %; otherwise normal.", lambda s, x: s.pnl >= 5, T8)
add("cover the hole", "When the day is below zero, sell at the smallest target (5, 8, 10 or 15 %) that brings the day back to +3 %; if none does, or the day is not below zero, normal.", lambda s, x, st: cover(s, x, 3) or N)
when("half stop once 15 % up", "When the day is +15 % or more, risk only 5 % on the next trade; otherwise normal.", lambda s, x: s.pnl >= 15, S5)
when("keep-a-little stop once 15 % up", "When the day is +15 % or more, never let a trade that reached +5 % fall below +1 %; otherwise normal.", lambda s, x: s.pnl >= 15, K5)
def aim(s, x, st):
    n = 100 * (1.2 / (1 + s.pnl / 100) - 1); return T5 if n <= 5 else T8 if n <= 8 else T10 if n <= 10 else T15 if n <= 15 else N
add("aim for a 20 % day", "Work out how much is still missing to make the day +20 % and sell at the next target (5, 8, 10, 15 %) at or above it; if more than 15 % is missing, normal.", aim)
when("same side as the last win", "If the account's last trade won and this one is on the same side, sell at +10 %; otherwise normal.", lambda s, x: bool(s.mine) and s.mine[-1].r > 0 and s.mine[-1].rr == x.rr, T10)
def switch(s, x, st):
    if s.mine and st.get("seen") != (s.day, len(s.mine)):
        st["seen"] = (s.day, len(s.mine))
        if s.mine[-1].r <= 0: st["k"] = 1 - st.get("k", 0)
    return (N, T15)[st.get("k", 0)]
add("keep the exit that won, change it after a loss", "Two exits, normal and sell at +15 %: stay with the one in use while it wins, change to the other after each losing trade, carried over to the next day.", switch)
add("smaller target with each trade", "First trade of the day normal, second sold at +15 %, third at +10 %, all later ones at +8 %.", lambda s, x, st: (N, T15, T10, T8)[min(3, len(s.mine))])
when("quick return", "If less than 15 minutes have passed since the account's last sale, sell at +15 %; otherwise normal.", lambda s, x: bool(s.mine) and s.t - s.mine[-1].o < 900, T15)
# ---- the book
when("one exit per book", "Pullback trades normal; Opening range trades sold at +15 %.", lambda s, x: x.book != "apex_edge", T15)
when("the book has few big winners lately", "If fewer than 35 % of the book's last 12 trades on earlier days made 15 % or more, sell at +15 %; otherwise normal.", lambda s, x: np.mean([r >= 15 for r in last(s, x.book, 12) or [15]]) < .35, T15)
when("the book is losing lately", "If the book won fewer than half of its last 10 trades on earlier days, sell at +10 %; otherwise normal.", lambda s, x: np.mean([r > 0 for r in last(s, x.book, 10) or [1]]) < .5, T10)
def cold(s, x): v = [r for _, _, B in s.past[-5:] for b in PAIR for r in B.get(b, [])]; return (np.mean(v) if v else 0) < 2
when("the pair is cold this week", "If the two books together averaged less than +2 % a trade over the last five sessions, sell at +15 %; otherwise normal.", cold, T15)
def won_last(s, x): v = [t.r for t in s.done if t.book == x.book]; return bool(v) and v[-1] > 0
when("the book has just won on paper", "If the book's last finished paper trade today won, sell this one at +15 %; otherwise normal.", won_last, T15)
# ---- the calendar and the clock
add("the exit changes with the clock", "First hour normal; from 10:15 to 12:35 keep +3 % once +10 % was reached; after that sell at +15 %.", lambda s, x, st: clock(s, x) or N)
when("expiry day: wait for +10", "On expiry day ignore the book's exit and wait for +10 % with no stop, out at 15:25; other days normal.", lambda s, x: s.facts['expiry'], W0)
when("day before expiry: half stop", "On the day before expiry risk only 5 %; other days normal.", lambda s, x: s.facts['eve'], S5)
when("Wednesday, the new week's contract", "On Wednesdays, when the weekly contract is newest, sell at +15 %; other days normal.", lambda s, x: s.facts['weekday'] == 2, T15)
when("big opening gap", "If the index opened more than 100 points away from the last close, sell at +15 % all day; otherwise normal.", lambda s, x: abs(s.facts['gap'] or 0) > 100, T15)
# ---- volatility and the price of the option
when("calm index", "If the 15-minute volatility of the index is under 12, sell at +15 %; otherwise normal.", lambda s, x: g(x, 'rv15_spot', 10) < 12, T15)
when("high VIX", "If India VIX is above 17, sell at +10 %; otherwise normal.", lambda s, x: g(x, 'vix', 16) > 17, T10)
def str15(s): a = s.straddle; return 100 * (a[-1] / a[-16] - 1) if len(a) > 15 and np.isfinite(a[-1] + a[-16]) else 0
when("options getting cheaper now", "If the at-the-money call plus put lost more than 1 % in the last 15 minutes, sell at +10 %; otherwise normal.", lambda s, x: str15(s) < -1, T10)
def sinceopen(s): a = ok(s.straddle); return 100 * (a[-1] / a[:5].mean() - 1) if len(a) > 5 else 0
when("options have melted since the open", "If the at-the-money call plus put is more than 10 % below its opening level, sell at +10 %; otherwise normal.", lambda s, x: sinceopen(s) < -10, T10)
def cheap(s): a, b = ok(s.straddle), ok(s.spot); return 100 * a[-1] / b[-1] if len(a) and len(b) else 1
when("cheap options", "If the at-the-money call plus put costs less than 0.8 % of the index, sell at +10 %; otherwise normal.", lambda s, x: cheap(s) < .8, T10)
when("tight spread", "If the option's buy-sell gap is under 0.17 %, sell at +10 %; otherwise normal.", lambda s, x: g(x, 'spread_pct', .2) < .17, T10)
when("the day's range is used up", "If the day has already moved more than 1.4 times its usual range, sell at +10 %; otherwise normal.", lambda s, x: g(x, 'range_vs_norm', 1) > 1.4, T10)
def ratio(s): a, b = ok(s.spot[-30:]), ok(s.straddle); return (a.max() - a.min()) / b[-1] if len(a) and len(b) else .2
when("index moves less than options charge", "If the index's range of the last 30 minutes is under a fifth of the call plus put price, sell at +15 %; otherwise normal.", lambda s, x: ratio(s) < .2, T15)
# ---- the shape of the index move
when("no push behind the signal", "If the index moved less than 15 points in the last five minutes, risk only 5 %; otherwise normal.", lambda s, x: weak(s, x), S5)
when("tired or sideways market", "If the system reads the market as exhausted or in a range, risk only 5 %; otherwise normal.", lambda s, x: x.f.get('regime') in ('EXHAUSTION', 'RANGE'), S5)
when("wandering hour", "If the last hour's movement was mostly back and forth (efficiency under 0.15), sell at +15 %; otherwise normal.", lambda s, x: g(x, 'er60', .3) < .15, T15)
def turns(s): a = ok(s.spot[-20:]); d = np.diff(a); return np.mean(d[1:] * d[:-1] < 0) if len(d) > 3 else .5
when("smooth last 20 minutes", "If fewer than 45 % of the last 20 one-minute moves reversed the one before, the move is already well run: sell at +15 %; otherwise normal.", lambda s, x: turns(s) < .45, T15)
def to100(s, x): a = ok(s.spot); return 99 if not len(a) else (100 - a[-1] % 100 if x.rr == 'CE' else a[-1] % 100)
when("round hundred just ahead", "If the next round hundred of the index is less than 25 points away in the trade's direction, sell at +10 %; otherwise normal.", lambda s, x: to100(s, x) < 25, T10)
when("against the day", "If the trade is against the day's move so far, sell at +15 %; otherwise normal.", lambda s, x: g(x, 'day_move', 0) * (1 if x.rr == 'CE' else -1) < 0, T15)
def ext(s, x): a = ok(s.spot); return 0 if not len(a) else (a.max() - a[-1] if x.rr == 'CE' else a[-1] - a.min())
when("far from the day's high or low", "If the index must still travel more than 40 points to reach the day's high (call) or low (put), sell at +15 %; otherwise normal.", lambda s, x: ext(s, x) > 40, T15)
when("wrong side of the average price", "If the index is on the wrong side of the day's volume-weighted average price for this trade, risk only 5 %; otherwise normal.", lambda s, x: x.f.get('vwap_side_with') is False, S5)
# ---- the other books and shares
when("few shares behind it", "If the share breadth in the trade's direction is under 0.2, sell at +15 %; otherwise normal.", lambda s, x: g(x, 'breadth_dir', .3) < .2, T15)
when("nobody agrees", "If fewer than three other books agree with the signal, sell at +15 %; otherwise normal.", lambda s, x: g(x, 'agree_same', 0) < 3, T15)
def med(s): v = [r for r in paper(s) if r > 0]; return np.median(v) if len(v) >= 5 else 99
when("paper winners are small", "If the usual winning paper trade of the last hour, all books, made under 6 %, sell at +15 %; otherwise normal.", lambda s, x: med(s) < 6, T15)
def loses(s): v = paper(s); return np.mean([r <= 0 for r in v]) if len(v) >= 8 else .5
when("paper books are losing", "If more than 55 % of all paper trades finished in the last hour lost, sell at +15 %; otherwise normal.", lambda s, x: loses(s) > .55, T15)
def side(s, x): v = [t.r for t in s.done if t.rr == x.rr and t.o >= s.t - 3600]; return np.mean(v) if len(v) >= 5 else 0
when("the side has been paying on paper", "If this side's paper trades of the last hour made money on average, much of the move is over: sell at +15 %; otherwise normal.", lambda s, x: side(s, x) > 0, T15)
when("many open trades on the same side", "If more paper books hold this side than the other, sell at +15 %; otherwise normal.", lambda s, x: sum(o.rr == x.rr for o in s.live) > sum(o.rr != x.rr for o in s.live), T15)
# ---- a fixed third book, exit by the day's result
add("breakout book rides, but on a half stop when up", "Pullback, Opening range and channel breakout (ch_break): the first two normal; the breakout book rides on its own exit, but risks only 5 % when the day is +5 % or more.", lambda s, x, st: (S5 if s.pnl >= 5 else OWN) if x.book == "ch_break" else N, PAIR + ("ch_break",))
# ---- combinations (8)
add("COMBO climb out, then protect", "Day below zero: the smallest target (5, 8, 10, 15 %) that brings it back above +1 %. Day +5 % or more: sell at +8 %. Otherwise normal.", first(cover, green))
add("COMBO climb out, protect, expiry waits", "As 'climb out, then protect', but on expiry day wait for +10 % with no stop.", first(expiry, cover, green))
add("COMBO protect, expiry waits", "Expiry day: wait for +10 % with no stop. Other days: sell at +8 % once the day is +5 %, else normal.", first(expiry, green))
add("COMBO weak push half stop, then protect", "Index moved under 15 points in five minutes: risk 5 %. Else, day +5 % or more: sell at +8 %. Otherwise normal.", first(weak, green))
add("COMBO weak push, protect, expiry waits", "Expiry day: wait for +10 % with no stop. Else index moved under 15 points in five minutes: risk 5 %. Else, day +5 % or more: sell at +8 %. Otherwise normal.", first(expiry, weak, green))
add("COMBO climb out, protect, expiry morning waits with a stop", "Expiry day before 11:15: wait for +10 % with a -30 % stop. Otherwise as 'climb out, then protect'.", first(lambda s, x: W10 if s.facts['expiry'] and s.min < 120 else None, cover, green))
add("COMBO climb out, then by the clock", "Day below zero: the target that brings it back above +1 %. Otherwise the exit by the clock.", first(cover, clock))
add("COMBO climb out, then protect, with a third book", "Pullback, Opening range and the m2.0_s0.6 book, all sold as in 'climb out, then protect'.", first(cover, green), PAIR + ("m2.0_s0.6",))
MECHS = M
