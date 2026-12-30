exec(open("D:/ApexOptions/research/sweet50/agent_clock/mech.py").read().split("MECHS = M")[0]); M.clear()
PB = "spot_pb45"
@add("Leader's quarter-hour", "09:30 to 09:45 belongs to the Leader alone; the live pair holds the panel at all other times.")
def quarter(a=15, b=30): return lambda s: pick(s, [L] if a <= s.min < b else PAIR)
@add("noon exam", "The pair; at 11:45, if the account is up on the day, it closes for the day, otherwise it goes on.")
def exam(q=150): return lambda s: None if s.min >= q and s.pnl > 0 else pick(s, PAIR)
@add("noon exam, losers go home", "The pair; from 11:45 it goes on only if the account is not down on the day.")
def exam2(q=150): return lambda s: None if s.min >= q and s.pnl < 0 else pick(s, PAIR)
@add("one shot near expiry", "On expiry day and the day before only the pair's first signal is bought, sold at +10 %; the plain pair on other days.")
def oneshot():
    def p(s):
        if s.facts["expiry"] or s.facts["eve"]: return None if s.mine else pick(s, PAIR, "sell +10")
        return pick(s, PAIR)
    return p
@add("start of the candle", "The pair, buying only in the first 10 minutes of each 15-minute candle.")
def candle(q=10, n=15): return lambda s: pick(s, PAIR) if s.min % n < q else None
@add("fresh book only", "The pair; a book's signal counts only if the same book has not signalled in the last 15 minutes.")
def freshbook():
    def p(s):
        r = {x.book for x in s.recent}; return pick(s, [b for b in PAIR if b not in r])
    return p
@add("filler after a long silence", "The pair; if the account has bought nothing for 90 minutes (or since the open), the Leader is let in until something is bought.")
def filler(q=90): return lambda s: pick(s, PAIR + ([L] if s.t - (s.mine[-1].o if s.mine else 0) >= q * 60 else []))
@add("late to the wave", "The pair, but not when the Leader has already been holding a paper trade on the same side for more than 20 minutes.")
def wave(q=20): return lambda s: pick(s, PAIR, ok=lambda x: not any(o.book == L and o.rr == x.rr and s.t - o.i > q * 60 for o in s.live))
@add("time to turn round", "The pair; a trade on the opposite side to the last one must wait 30 minutes after that one closed.")
def turn(q=30): return lambda s: pick(s, PAIR, ok=lambda x: not s.mine or x.rr == s.mine[-1].rr or s.t - s.mine[-1].o >= q * 60)
@add("no repeat in a hurry", "The pair; a trade on the same side as the last one must wait 30 minutes after that one closed.")
def repeat(q=30): return lambda s: pick(s, PAIR, ok=lambda x: not s.mine or x.rr != s.mine[-1].rr or s.t - s.mine[-1].o >= q * 60)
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
@add("Opening range by its own clock", "Pullback all day; Opening range only before 10:30 and after 11:45.")
def orb_clock(a=75, b=150): return lambda s: pick(s, [A] if a <= s.min < b else PAIR)
@add("early loss, long lunch", "The pair; if the account is down at any time before 11:45, it sits out until 11:45.")
def longlunch(q=150, a=45): return lambda s: None if a <= s.min < q and s.pnl < 0 else pick(s, PAIR)
@add("noon direction", "The pair; from 11:45 the Leader too, only in the direction of the index's move since 09:15.")
def noondir(q=150, w=1):
    def p(s):
        v = s.spot[~np.isnan(s.spot)]; mv = v[-1] - v[0] if len(v) else 0
        return pick(s, PAIR) or (pick(s, [L], ok=lambda x: w * mv * sgn(x) > 0) if q <= s.min < 285 else None)
    return p
@add("Leader against the gap", "The pair all day; the Leader may join before 14:00 only for trades against the opening gap.")
def leadgap(q=285): return lambda s: pick(s, PAIR) or (pick(s, [L], ok=lambda x: gap(s) * sgn(x) < 0) if s.min < q else None)
@add("same hour yesterday", "The pair; a book is refused if its trades bought in the same part of the previous session lost money.")
def yester():
    z = Clockbook()
    def p(s):
        z.see(s); k = slot(s.min); bad = defaultdict(float)
        for x in z.old:
            if x[0] == z.k - 1 and slot(x[3]) == k: bad[x[1]] += x[4]
        return pick(s, [b for b in PAIR if bad.get(b, 0) >= 0])
    return p
@add("45-minute lease", "The pair always; the Leader and the steady book (t28_tt8) are let in for 45 minutes after each of their own winning trades closes, and are out again after a loss.")
def lease(q=45, bk=(L, T)):
    def p(s):
        last = {}
        for x in s.done:
            if x.book in bk: last[x.book] = x
        return pick(s, PAIR + [b for b in bk if b in last and last[b].r > 0 and s.t - last[b].o <= q * 60])
    return p
@add("closing specialist", "The pair until 14:00; after that the 45-minute pullback book (spot_pb45) alone, sold at +10 %.")
def closer(q=285): return lambda s: pick(s, PAIR) if s.min < q else pick(s, [PB], "sell +10")
@add("opening specialist", "Before 09:30 the 45-minute pullback book (spot_pb45) joins Pullback and is sold at +10 %; the plain pair after.")
def opener(q=15): return lambda s: pick(s, [A, (PB, "sell +10")]) if s.min < q else pick(s, PAIR)
@add("steady book mid-morning", "The pair; from 10:30 to 11:00 the steady book (t28_tt8) replaces it, sold at +10 %.")
def midm(a=75, b=105): return lambda s: pick(s, [(T, "sell +10")]) if a <= s.min < b else pick(s, PAIR)
@add("closing bell nerves", "The pair; after 14:00 only one more trade is allowed.")
def onelate(q=285): return lambda s: None if s.min >= q and any(x.i >= q * 60 for x in s.mine) else pick(s, PAIR)
@add("opening half-hour one trade", "The pair; only one trade may be bought before 10:00.")
def oneearly(q=45): return lambda s: None if s.min < q and s.mine else pick(s, PAIR)
@add("how long the day's trades last", "The pair; silent while the median paper trade closed in the last hour lived under 6 minutes: a market of quick stops.")
def quick(q=6):
    def p(s):
        v = [(x.o - x.i) / 60 for x in s.done if s.t - x.o <= 3600]
        return None if len(v) >= 10 and np.median(v) < q else pick(s, PAIR)
    return p
@add("new high or low by the clock", "The pair before 11:45; later only within 60 minutes of the index's last new high or low of the day.")
def newext(q=60, a=150):
    def p(s):
        if s.min < a: return pick(s, PAIR)
        v = s.spot; n = len(v); l = max(int(np.nanargmax(v)), int(np.nanargmin(v))); return pick(s, PAIR) if n - l <= q else None
    return p
@add("direction of the first extreme", "After 10:15 the pair buys calls only if the day's low came before its high, puts only if the high came first.")
def extorder(q=60):
    def p(s):
        if s.min < q: return pick(s, PAIR)
        up = np.nanargmin(s.spot) < np.nanargmax(s.spot); return pick(s, PAIR, ok=lambda x: (x.rr == "CE") == up)
    return p
@add("half-hour before the turn", "The pair, not in the 10 minutes either side of 11:00, 12:00, 13:00 and 14:00.")
def roundhour(w=5): return lambda s: None if s.min > 60 and min((s.min + 15) % 60, 60 - (s.min + 15) % 60) <= w else pick(s, PAIR)
@add("Leader far from expiry only", "The pair, and before 14:00 the Leader too, except on expiry day and the day before, when only Pullback trades.")
def farlead(q=285): return lambda s: pick(s, [A]) if s.facts["expiry"] or s.facts["eve"] else pick(s, PAIR + ([L] if s.min < q else []))
@add("early finish on expiry", "The pair; on expiry day nothing between 09:30 and 10:00 and the Leader alone after 11:45.")
def expmix(): return lambda s: pick(s, PAIR) if not s.facts["expiry"] else pick(s, [L]) if s.min >= 150 or 15 <= s.min < 45 else pick(s, PAIR)
@add("days without an expiry nearby", "Silent on the day before expiry; the pair on all other days.")
def evoff(): return lambda s: None if s.facts["eve"] else pick(s, PAIR)
