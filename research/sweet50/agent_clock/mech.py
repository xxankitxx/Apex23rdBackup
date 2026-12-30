"""The clock and the calendar: 50 ways to let books into the live account and send them out by time alone."""
import numpy as np
from collections import defaultdict
A, O, L, T = "apex_edge", "spot_orb45", "c20_9y", "t28_tt8"          # Pullback, Opening range, Leader, the steady all-day book
PAIR = [A, O]
def pick(s, books, ex="own", ok=None):
    for b in books:
        b, e = b if isinstance(b, tuple) else (b, ex)
        for k, x in enumerate(s.sigs):
            if x.book == b and (ok is None or ok(x)): return k, e
def simple(f):                                                         # a rule with no memory
    return lambda: f
gap = lambda s: s.facts["gap"] or 0.
sgn = lambda x: 1 if x.rr == "CE" else -1
def slot(m):                                                           # nine parts of the day
    for i, h in enumerate((15, 30, 45, 75, 105, 150, 195, 285)):
        if m < h: return i
    return 8
class Clockbook:
    """Remembers, by itself, every finished paper trade with the minute it was bought. New trades are added to memory as days pass."""
    def __init__(z): z.day = None; z.n = 0; z.today = []; z.old = []; z.k = 0; z.facts = None
    def see(z, s):
        if s.day != z.day:
            if z.day is not None: z.k += 1
            z.old += z.today; z.today = []; z.day = s.day; z.n = 0; new = True
        else: new = False
        for x in s.done[z.n:]:
            if x.book in KEEP: z.today.append((z.k, x.book, x.rr, x.i // 60, x.r, (x.o - x.i) / 60, dict(s.facts)))
        z.n = len(s.done); return new
PB = "spot_pb45"
KEEP = {A, O, L, T}                                                   # the only books any memory below needs
MINE = KEEP | {PB}
quiet_sec = lambda s: not any(x.book in MINE for x in s.sigs)           # nothing here that any rule could buy
M = []
def add(name, how):
    def d(f): M.append(dict(name=name, how=how, make=f)); return f
    return d

@add("lunch guest", "The pair all day; the Leader is let in as a third book only from 11:45 to 14:00.")
def lunch_guest(c=150, d=285): return lambda s: pick(s, PAIR + ([L] if c <= s.min < d else []))
@add("quiet second quarter-hour", "The pair, but no buying from 09:30 to 10:00, when the opening move is being tested.")
def quiet_open(a=15, b=45): return lambda s: None if a <= s.min < b else pick(s, PAIR)
@add("late-morning silence", "The pair, but no buying from 11:00 to 11:45.")
def quiet_late(a=105, b=150): return lambda s: None if a <= s.min < b else pick(s, PAIR)
@add("home by two", "The pair, with no new trade after 14:00.")
def home(q=285): return lambda s: pick(s, PAIR) if s.min < q else None
@add("sleep in", "The pair, with no trade before 10:00.")
def sleep_in(q=45): return lambda s: pick(s, PAIR) if s.min >= q else None
@add("two sessions with a siesta", "The pair until 10:30 and again after 13:15, nothing between.")
def siesta(a=75, b=240): return lambda s: None if a <= s.min < b else pick(s, PAIR)
@add("one trade per shift", "The day is cut at 10:00, 11:45 and 13:15; the pair may take one trade in each part.")
def per_shift(cuts=(45, 150, 240)):
    f = lambda m: sum(m >= c for c in cuts)
    return lambda s: None if s.mine and f(s.mine[-1].i // 60) == f(s.min) else pick(s, PAIR)
@add("earned by the clock", "One trade is granted at the open and one more every 40 minutes; the pair may never have used more than granted.")
def accrue(q=40): return lambda s: pick(s, PAIR) if len(s.mine) < 1 + s.min // q else None
@add("hourly rotation", "Pullback, Opening range, Leader hold the panel in turn, an hour each, starting with Pullback at 09:15.")
def rotate(q=60, order=(A, O, L)): return lambda s: pick(s, [order[s.min // q % len(order)]])
@add("baton by trade number", "The first trade of the day is Pullback's or Opening range's; from the second trade on the Leader is admitted beside them before 14:00.")
def baton(): return lambda s: pick(s, PAIR + ([L] if s.mine and s.min < 285 else []))
@add("Pullback alone near expiry", "On expiry day and the day before only Pullback trades; the pair on all other days.")
def near_exp(): return lambda s: pick(s, [A] if s.facts["expiry"] or s.facts["eve"] else PAIR)
@add("expiry day off", "The pair every day except expiry day, when nothing is bought.")
def exp_off(): return lambda s: None if s.facts["expiry"] else pick(s, PAIR)
@add("expiry shift for the Leader", "On expiry day the Leader joins the pair only before 10:00 and from 11:45 to 13:15; otherwise the plain pair.")
def exp_lead(a=45, b=150, c=240): return lambda s: pick(s, PAIR + ([L] if s.facts["expiry"] and (s.min < a or b <= s.min < c) else []))
@add("expiry afternoon silent", "The pair, but on expiry day nothing after 11:45, when options lose value fastest.")
def exp_pm(q=150): return lambda s: None if s.facts["expiry"] and s.min >= q else pick(s, PAIR)
@add("first session of the week", "On the first session after a weekend or holiday only Pullback trades; the pair on others.")
def after_break():
    import datetime as D
    def p(s):
        if s.past:
            g = (D.date.fromisoformat(str(s.day)[:10]) - D.date.fromisoformat(str(s.past[-1][0])[:10])).days
            if g > 1: return pick(s, [A])
        return pick(s, PAIR)
    return p
@add("exit by days to expiry", "The pair with its own exits, except on expiry day and the day before, when it sells at +10 %.")
def exit_exp(e="sell +10"): return lambda s: pick(s, PAIR, e if s.facts["expiry"] or s.facts["eve"] else "own")
@add("month-end rest", "The pair, silent on the last and first two calendar days of a month.")
def month():
    import datetime as D
    def p(s):
        d = D.date.fromisoformat(str(s.day)[:10]); nx = d + D.timedelta(2)
        return None if d.day <= 2 or nx.month != d.month else pick(s, PAIR)
    return p
@add("small gap Leader, big gap pair", "The Leader alone when NIFTY opened within 75 points of yesterday's close, the pair on a bigger gap.")
def gap_size(q=75): return lambda s: pick(s, [L] if abs(gap(s)) < q else PAIR)
@add("fight the gap early", "Until 10:15 the pair may only buy against the opening gap; after that either way.")
def gap_against(q=60): return lambda s: pick(s, PAIR, ok=lambda x: s.min >= q or gap(s) * sgn(x) <= 0)
@add("gap wait", "Waiting time before the first trade grows with the gap: one minute for every 5 points, 45 minutes at most.")
def gap_wait(k=5, m=45): return lambda s: None if s.min < min(m, abs(gap(s)) / k) else pick(s, PAIR)
@add("gap filled first", "On a gap above 50 points the Leader joins the pair only once the index has come back to yesterday's close; on smaller gaps from 11:45.")
def gap_fill(q=50):
    def p(s):
        g = gap(s); sp = s.spot[~np.isnan(s.spot)]
        if abs(g) > q: f = len(sp) > 0 and ((sp.min() <= sp[0] - g) if g > 0 else (sp.max() >= sp[0] - g))
        else: f = s.min >= 150
        return pick(s, PAIR + ([L] if f else []))
    return p
@add("exit by the hour", "The pair; own exits before 13:15, sell at +10 % after, when there is less time for a big move.")
def exit_hour(q=240, e="sell +10"): return lambda s: pick(s, PAIR, "own" if s.min < q else e)
@add("quick opening, patient rest", "The pair; trades bought in the 09:30-10:00 window sell at +5 % with a 10 % stop, all others use their own exits.")
def exit_open(a=15, b=45, e="sell +5, stop -10"): return lambda s: pick(s, PAIR, e if a <= s.min < b else "own")
@add("each hour's learned book", "In each of nine parts of the day, the one book of the pair, Leader or steady book with the best average so far for trades bought in that part, if it is above zero; pair until three trades are known.")
def hour_best(books=(A, O, L, T), n=3):
    z = Clockbook()
    def p(s):
        z.see(s)
        if quiet_sec(s): return None
        k = slot(s.min); R = defaultdict(list)
        for x in z.old:
            if slot(x[3]) == k and x[1] in books: R[x[1]].append(x[4])
        R = {b: np.mean(v) for b, v in R.items() if len(v) >= n}
        if not R: return pick(s, PAIR)
        b = max(R, key=R.get); return pick(s, [b]) if R[b] > 0 else None
    return p
@add("time left to work", "A trade of the pair or Leader is taken only if the time left to 15:15 is at least twice that book's usual holding time so far; the Leader only after 11:45.")
def time_left(q=2., d=150):
    z = Clockbook()
    def p(s):
        z.see(s)
        if quiet_sec(s): return None
        ok = []
        for b in PAIR + ([L] if s.min >= d else []):
            v = [x[5] for x in z.old if x[1] == b]
            if len(v) < 5 or 360 - s.min >= q * np.median(v): ok.append(b)
        return pick(s, ok)
    return p
@add("busy for the hour", "The pair trades only when at least as many paper signals came in the last 15 minutes as is usual for that part of the day.")
def busy(sign=1):
    H = defaultdict(list); st = dict(m=-1)
    def p(s):
        k = slot(s.min); v = H[k]; n = len(s.recent); r = len(v) < 20 or sign * (n - np.median(v)) >= 0
        if s.min != st["m"]: st["m"] = s.min; v.append(n)
        return pick(s, PAIR) if r else None
    return p
@add("side of the first half-hour", "After 09:45 the pair buys calls only while the index is above the middle of its first 30 minutes, puts only below.")
def first_half(q=30):
    def p(s):
        if s.min <= q: return pick(s, PAIR)
        a = s.spot[:q]; mid = (np.nanmax(a) + np.nanmin(a)) / 2; now = s.spot[-1]
        return pick(s, PAIR, ok=lambda x: np.isnan(now) or (now - mid) * sgn(x) >= 0)
    return p
@add("late trades need a day that has moved", "The pair before 11:45; after it only if the day's range so far is larger than the usual full range at that minute on earlier days.")
def range_clock(q=150):
    H = {}; st = dict(d=None, cur=None)
    def p(s):
        if st["d"] != s.day:
            if st["cur"] is not None: H[st["d"]] = st["cur"]
            st["d"] = s.day
        st["cur"] = s.spot
        if s.min < q or len(H) < 3: return pick(s, PAIR)
        rg = lambda v: np.nanmax(v) - np.nanmin(v)
        u = np.median([rg(v[:s.min]) for v in H.values()]); return pick(s, PAIR) if rg(s.spot) >= u else None
    return p
@add("decay faster than the clock", "The pair is silent when the at-the-money straddle has lost more in the last 30 minutes than 6 % of its price.")
def decay(q=.06):
    def p(s):
        v = s.straddle
        if len(v) > 31 and v[-1] < v[-31] * (1 - q): return None
        return pick(s, PAIR)
    return p
@add("Leader's quarter-hour", "09:30 to 09:45 belongs to the Leader alone; the live pair holds the panel at all other times.")
def quarter(a=15, b=30): return lambda s: pick(s, [L] if a <= s.min < b else PAIR)
@add("steady book mid-morning", "The pair; from 10:30 to 11:00 the steady book (t28_tt8) replaces it, sold at +10 %.")
def midm(a=75, b=105): return lambda s: pick(s, [(T, "sell +10")]) if a <= s.min < b else pick(s, PAIR)
@add("first hour picks the roster", "At 10:15 the index's range so far is compared with earlier days at that minute: wider than usual keeps the pair, narrower adds the Leader for the rest of the day.")
def hour_range(q=60, inv=False):
    H = {}; st = dict(d=None, cur=[])
    def p(s):
        if st["d"] != s.day:
            if len(st["cur"]) >= q: H[st["d"]] = np.nanmax(st["cur"][:q]) - np.nanmin(st["cur"][:q])
            st["d"] = s.day
        st["cur"] = s.spot
        if s.min < q or len(H) < 3: return pick(s, PAIR)
        w = np.nanmax(s.spot[:q]) - np.nanmin(s.spot[:q]) >= np.median(list(H.values()))
        return pick(s, PAIR if w != inv else PAIR + [L])
    return p
@add("Leader against the gap", "The pair all day; the Leader may join before 14:00 only for trades against the opening gap.")
def leadgap(q=285): return lambda s: pick(s, PAIR) or (pick(s, [L], ok=lambda x: gap(s) * sgn(x) < 0) if s.min < q else None)
@add("same hour yesterday", "The pair; a book is refused if its trades bought in the same part of the previous session lost money.")
def yester():
    z = Clockbook()
    def p(s):
        z.see(s)
        if quiet_sec(s): return None
        k = slot(s.min); bad = defaultdict(float)
        for x in z.old:
            if x[0] == z.k - 1 and slot(x[3]) == k: bad[x[1]] += x[4]
        return pick(s, [b for b in PAIR if bad.get(b, 0) >= 0])
    return p
@add("new high or low by the clock", "The pair before 11:45; later only within 60 minutes of the index's last new high or low of the day.")
def newext(q=60, a=150):
    def p(s):
        if s.min < a: return pick(s, PAIR)
        v = s.spot; n = len(v); l = max(int(np.nanargmax(v)), int(np.nanargmin(v))); return pick(s, PAIR) if n - l <= q else None
    return p
@add("noon exam", "The pair; at 11:45, if the account is up on the day, it closes for the day, otherwise it goes on.")
def exam(q=150): return lambda s: None if s.min >= q and s.pnl > 0 else pick(s, PAIR)
@add("closing specialist", "The pair until 14:00; after that the 45-minute pullback book (spot_pb45) alone, sold at +10 %.")
def closer(q=285): return lambda s: pick(s, PAIR) if s.min < q else pick(s, [PB], "sell +10")
@add("no repeat in a hurry", "The pair; a trade on the same side as the last one must wait 30 minutes after that one closed.")
def repeat(q=30): return lambda s: pick(s, PAIR, ok=lambda x: not s.mine or x.rr != s.mine[-1].rr or s.t - s.mine[-1].o >= q * 60)
@add("morning's better side", "The pair; after 11:45 only on the side (calls or puts) whose paper trades bought before 11:45 did better on average.")
def mside(q=150):
    def p(s):
        if s.min < q: return pick(s, PAIR)
        v = {r: [x.r for x in s.done if x.rr == r and x.i < q * 60] for r in ("CE", "PE")}
        if min(map(len, v.values())) < 5: return pick(s, PAIR)
        w = max(v, key=lambda r: np.mean(v[r])); return pick(s, PAIR, ok=lambda x: x.rr == w)
    return p
@add("panel shrinks with the day", "Pullback, Opening range and Leader until 09:45, the pair until 11:45, Pullback alone after.")
def shrink(): return lambda s: pick(s, [L, A, O] if s.min < 30 else PAIR if s.min < 150 else [A])
@add("panel grows with the day", "Pullback alone from the open, Opening range added at 10:00, the Leader added at 11:45, all out except Pullback at 14:00.")
def grow(): return lambda s: pick(s, [A] if s.min < 45 or s.min >= 285 else PAIR + ([L] if s.min >= 150 else []))
@add("opening premium melt", "The pair; if by 09:45 the at-the-money straddle has lost more than 8 % since the open, nothing is bought until 10:15.")
def melt(q=.08):
    def p(s):
        v = s.straddle[~np.isnan(s.straddle)]
        return None if 30 <= s.min < 60 and len(v) > 25 and v[29 if len(v) > 29 else -1] < v[0] * (1 - q) else pick(s, PAIR)
    return p
# ---- eight combinations of the best single ideas above
near = lambda s: s.facts["expiry"] or s.facts["eve"]
base = lambda s: [A] if near(s) else PAIR                              # Pullback alone on expiry day and its eve
quarter_ = lambda s: 15 <= s.min < 30
mid_ = lambda s: 75 <= s.min < 105
def melting(s, q=.06): v = s.straddle; return len(v) > 31 and v[-1] < v[-31] * (1 - q)
def moving(s, q=60, a=150):
    if s.min < a: return True
    v = s.spot; return len(v) - max(int(np.nanargmax(v)), int(np.nanargmin(v))) <= q
CAL = "The Leader alone 09:30-09:45; otherwise Pullback alone on expiry day and its eve and the live pair on other days"
@add("calendar panel", CAL + ".")
def c1(): return lambda s: pick(s, [L] if quarter_(s) else base(s))
@add("calendar panel, silent in a melt", CAL + "; nothing is bought when the at-the-money straddle has lost more than 6 % in 30 minutes.")
def c2(): return lambda s: None if melting(s) else pick(s, [L] if quarter_(s) else base(s))
@add("calendar panel with steady mid-morning", CAL + "; from 10:30 to 11:00 the steady book (t28_tt8) takes over, sold at +10 %.")
def c3(): return lambda s: pick(s, [L] if quarter_(s) else [(T, "sell +10")] if mid_(s) else base(s))
@add("full timetable", CAL + "; from 10:30 to 11:00 the steady book (t28_tt8) takes over, sold at +10 %; nothing is bought when the at-the-money straddle has lost more than 6 % in 30 minutes.")
def c4(): return lambda s: None if melting(s) else pick(s, [L] if quarter_(s) else [(T, "sell +10")] if mid_(s) else base(s))
@add("full timetable, sell at +15", CAL + "; from 10:30 to 11:00 the steady book (t28_tt8) takes over, sold at +10 %; every other trade is sold at +15 % or by its book's own exit; nothing is bought when the at-the-money straddle has lost more than 6 % in 30 minutes.")
def c5(e="sell +15", q=.06): return lambda s: None if melting(s, q) else pick(s, [L] if quarter_(s) else [(T, "sell +10")] if mid_(s) else base(s), e)
@add("calendar panel, moving market only", CAL + "; after 11:45 a trade also needs the index to have made a new high or low of the day in the last 60 minutes.")
def c6(): return lambda s: pick(s, [L] if quarter_(s) else base(s)) if moving(s) else None
@add("calendar panel, noon exam", CAL + "; nothing is bought when the straddle has lost more than 6 % in 30 minutes, and from 11:45 nothing more is bought on a day that is in profit.")
def c7(): return lambda s: None if melting(s) or (s.min >= 150 and s.pnl > 0) else pick(s, [L] if quarter_(s) else base(s))
@add("Leader's quarter-hour and gap fighter", "The Leader alone 09:30-09:45; otherwise the live pair, joined until 14:00 by the Leader for trades against the opening gap only.")
def c8(): return lambda s: pick(s, [L]) if quarter_(s) else pick(s, PAIR) or (pick(s, [L], ok=lambda x: gap(s) * sgn(x) < 0) if s.min < 285 else None)
MECHS = M
