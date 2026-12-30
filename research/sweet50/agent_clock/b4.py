src=open("D:/ApexOptions/research/sweet50/agent_clock/b2.py").read(); exec(src); M.clear()
@add("quarter-hour audition", "The pair; a book of the Leader, the steady book (t28_tt8) and the 45-minute pullback (spot_pb45) whose own paper trade bought 09:15-09:45 won joins the panel from 11:45 to 14:00.")
def audition(q=30, a=150, z=285, bk=(L, T, PB)):
    def p(s):
        ok = [b for b in bk if (lambda v: v and sum(v) > 0)([x.r for x in s.done if x.book == b and x.i < q * 60])] if a <= s.min < z else []
        return pick(s, PAIR + ok)
    return p
@add("morning's better side", "The pair; after 11:45 only on the side (calls or puts) whose paper trades bought before 11:45 did better on average.")
def mside(q=150):
    def p(s):
        if s.min < q: return pick(s, PAIR)
        v = {r: [x.r for x in s.done if x.rr == r and x.i < q * 60] for r in ("CE", "PE")}
        if min(map(len, v.values())) < 5: return pick(s, PAIR)
        w = max(v, key=lambda r: np.mean(v[r])); return pick(s, PAIR, ok=lambda x: x.rr == w)
    return p
@add("last hour with the day", "The pair; after 14:00 only in the direction of the index's move since 09:15.")
def lastday(q=285):
    def p(s):
        v = s.spot[~np.isnan(s.spot)]
        return pick(s, PAIR) if s.min < q else pick(s, PAIR, ok=lambda x: (v[-1] - v[0]) * sgn(x) > 0)
    return p
@add("dead hour", "The pair; silent after 10:15 while the last 60 minutes covered less than 35 % of the day's whole range.")
def dead(q=.35):
    def p(s):
        if s.min < 61: return pick(s, PAIR)
        rg = lambda v: np.nanmax(v) - np.nanmin(v)
        return pick(s, PAIR) if rg(s.spot[-60:]) >= q * rg(s.spot) else None
    return p
@add("Pullback afternoons", "The pair until 11:45, Pullback alone from then on.")
def pullpm(q=150): return lambda s: pick(s, PAIR if s.min < q else [A])
@add("opening premium melt", "The pair; if by 09:45 the at-the-money straddle has lost more than 8 % since the open, nothing is bought until 10:15.")
def melt(q=.08):
    def p(s):
        v = s.straddle[~np.isnan(s.straddle)]
        return None if 30 <= s.min < 60 and len(v) > 25 and v[29 if len(v) > 29 else -1] < v[0] * (1 - q) else pick(s, PAIR)
    return p
@add("same weekday last week", "The pair; a book is refused if it lost money in total on the last earlier session of the same weekday.")
def lastwk():
    def p(s):
        P = [r for d, f, r in s.past if f["weekday"] == s.facts["weekday"]]
        return pick(s, [b for b in PAIR if not P or sum(P[-1].get(b, [])) >= 0])
    return p
@add("first signals only until ten", "Before 10:00 only the first signal of each book of the pair; after 10:00 every signal.")
def firstsig(q=45): return lambda s: pick(s, [b for b in PAIR if s.min >= q or b not in {x.book for x in s.done} | {x.book for x in s.live}])
@add("tide of the last hour", "The pair before 10:30; later only in the direction of the index's move over the last 60 minutes.")
def tide(n=60, w=1):
    def p(s):
        if s.min < 75: return pick(s, PAIR)
        mv = s.spot[-1] - s.spot[-n]; return pick(s, PAIR, ok=lambda x: not mv * mv > 0 or w * mv * sgn(x) > 0)
    return p
@add("tide inverse","")
def tidei(): return tide(60,-1)
@add("panel grows with the day", "Pullback alone from the open, Opening range added at 10:00, the Leader added at 11:45, all out except Pullback at 14:00.")
def grow(): return lambda s: pick(s, [A] if s.min < 45 or s.min >= 285 else PAIR + ([L] if s.min >= 150 else []))
@add("panel shrinks with the day", "Pullback, Opening range and Leader until 09:45, the pair until 11:45, Pullback alone after.")
def shrink(): return lambda s: pick(s, [L, A, O] if s.min < 30 else PAIR if s.min < 150 else [A])
@add("Monday to Friday targets", "The pair sells at +15 % in the first two sessions after an expiry (far from expiry) and uses its own exits later.")
def t15(q=2):
    def p(s):
        n = 0
        for d, f, _ in reversed(s.past):
            if f["expiry"]: break
            n += 1
        return pick(s, PAIR, "sell +15" if n < q else "own")
    return p
near=lambda s:s.facts["expiry"] or s.facts["eve"]
base=lambda s:[A] if near(s) else PAIR
Q=lambda s:15<=s.min<30; Mi=lambda s:75<=s.min<105
def dec(s,q=.06): v=s.straddle; return len(v)>31 and v[-1]<v[-31]*(1-q)
def ext(s,q=60,a=150):
    if s.min<a: return True
    v=s.spot; return len(v)-max(int(np.nanargmax(v)),int(np.nanargmin(v)))<=q
def C(n,f): add("C "+n,"")(lambda:f)
C("quarter+ext",lambda s:pick(s,[L] if Q(s) else PAIR) if ext(s) else None)
C("quarter+near+ext",lambda s:pick(s,[L] if Q(s) else base(s)) if ext(s) else None)
C("quarter+near+ext+decay+mid",lambda s:pick(s,[L] if Q(s) else [(T,"sell +10")] if Mi(s) else base(s)) if ext(s) and not dec(s) else None)
C("quarter+near+decay sell15",lambda s:None if dec(s) else pick(s,[L] if Q(s) else base(s),"sell +15"))
C("quarter+near+mid+decay sell15",lambda s:None if dec(s) else pick(s,[L] if Q(s) else [(T,"sell +10")] if Mi(s) else base(s),"sell +15"))
C("quarter+near+decay sell20",lambda s:None if dec(s) else pick(s,[L] if Q(s) else base(s),"sell +20"))
C("near+decay",lambda s:None if dec(s) else pick(s,base(s)))
C("near+exam",lambda s:None if s.min>=150 and s.pnl>0 else pick(s,base(s)))
C("quarter+near+decay+exam",lambda s:None if dec(s) or s.min>=150 and s.pnl>0 else pick(s,[L] if Q(s) else base(s)))
