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
def o75(m,s,x,b): return b and s.min>=60 and b.n>=4 and b.wr>=.75 and b.wr
def top2(m,s,x,b):
    if s.min<45: return None
    if 'p' not in m.mem: m.mem['p']=[q.name for q in m.top(lambda q:q.sum,m.asof(2700),lambda q:q.n>=2 and q.wr>=.75)[:2]]
    m.mem['p']=[q for q in m.mem['p'] if m.T[q].wr>=.75 or m.T[q].sum>=80]
    return x.book in m.mem['p'] and b.sum
def up80(m,s,x,b): return b and b.sum>=80 and b.sum
def laggard(m,s,x,b): return b and b.n>=3 and b.w==0 and -b.sum
def pf(m,s,x,b):
    if not b or b.n<3: return None
    g=sum(r for r in b.rs if r>0); l=-sum(r for r in b.rs if r<0); return g>3*max(l,3) and g/max(l,3)
def tstat(m,s,x,b):
    if not b or b.n<3: return None
    v=b.avg/(st.stdev(b.rs)+3)*math.sqrt(b.n); return v>1.7 and v
def newhigh(m,s,x,b): return b and b.n>=4 and b.sum>=b.hi and b.lo<-10 and b.sum
def comeback(m,s,x,b): return b and b.lo<=-20 and b.sum>0 and b.sum
def gentle(m,s,x,b): return b and b.n>=3 and min(b.rs)>-6 and b.sum>10 and b.sum
def sidebook(m,s,x,b):
    r=[y.r for y in b.tr if y.rr==x.rr] if b else []; return len(r)>=2 and min(r)>0 and sum(r)
def ucb(m,s,x,b):
    if len(m.done)<50 or not b: return None
    f=lambda q:q.wr-.5/math.sqrt(q.n)
    return f(b)>=sorted((f(q) for q in m.T.values()),reverse=True)[1] and f(b)
def cut(m,s,x,b):
    if s.min<60: return None
    alive=set(q.name for q in m.asof(1800).values())
    for t in range(3600,s.t+1,1800):
        T=m.asof(t); L=[q.name for q in m.top(lambda q:q.sum,T) if q.name in alive]; alive=set(L[:max(3,len(L)//2)])
    return x.book in alive and b.sum
def second(m,s,x,b): return b and b.n==1 and b.last>=15 and b.last
def climb(m,s,x,b):
    if s.min<60 or not b: return None
    r=lambda T:{q.name:i for i,q in enumerate(m.top(lambda q:q.sum,T))}
    if 'c' not in m.mem or m.mem['c'][0]!=s.t//600:
        t=s.t//600*600; A=r(m.asof(t-1800)); Z=r(m.asof(t)); m.mem['c']=(s.t//600,sorted(((A[q]-Z[q],q) for q in Z if q in A),reverse=True)[:3])
    return next((g for g,q in m.mem['c'][1] if q==x.book),None)
def gapone(m,s,x,b):
    L=m.top(lambda q:q.sum)[:2]; return len(L)>1 and L[0].name==x.book and L[0].sum>=1.5*max(L[1].sum,10) and L[0].sum

# ---- readings of today's finished paper trades
N = lambda v, d: d if v is None else v
def seq(m, x, k=9999, mine=True): return [y.r for y in m.done if (y.rr == x.rr) == mine][-k:]
def tst(b, th):
    if not b or b.n < 3: return None
    v = b.avg / (st.stdev(b.rs) + 3) * math.sqrt(b.n); return v > th and v
def L10(m, s=None, x=None, b=None): return pairsum(m) < 10
def opp43(m, s, x, b): return N(opp(m, x), 0) < 43
def sideavg(m, s, x, b): a, o = seq(m, x), seq(m, x, 9999, False); return len(a) < 5 or len(o) < 5 or sum(a) / len(a) > sum(o) / len(o)
def oppbooks(m, s, x, b):
    d = {}
    for y in m.done:
        if y.rr != x.rr: d[y.book] = d.get(y.book, 0) + y.r
    return len(d) < 5 or sum(v > 0 for v in d.values()) / len(d) < .35
def notbottom(m, s, x, b): L = [q.name for q in m.top(lambda q: q.sum)]; return not b or L.index(b.name) / len(L) < .67
def ledside(m, s, x, b): r = [y.rr == x.rr for q in m.top(lambda q: q.sum)[:10] for y in q.tr if y.r > 0]; return len(r) < 5 or sum(r) / len(r) >= .5
def ledlast(m, s, x, b): L = m.top(lambda q: q.sum)[:10]; return len(L) < 10 or sum(q.last > 0 for q in L) >= 6
def stable(m, s, x, b):
    r = []
    for u in (0, 1800, 3600):
        A, O = [share([y.r for y in m.done if (y.rr == x.rr) == q and s.t - u - 1800 < y.o <= s.t - u]) for q in (True, False)]
        if A is not None and O is not None: r.append(A >= O)
    return len(r) < 2 or sum(r) * 2 >= len(r)
def warming(m, s, x, b): a = share([y.r for y in m.done if y.o > s.t - 1800]); o = share([y.r for y in m.done if y.o <= s.t - 1800]); return a is None or o is None or a >= o - 3
def giveback(m, s, x, b): L = m.top(lambda q: q.hi); return not L or L[0].hi < 20 or L[0].sum >= .6 * L[0].hi
def persist(m, s, x, b):
    t = s.t // 1800 * 1800
    if t < 5400 or not b: return None
    for u in (t, t - 1800, t - 3600):
        T = m.asof(u)
        if x.book not in T or sum(q.sum > T[x.book].sum for q in T.values()) >= 5: return None
    return b.sum
def hyst(m, s, x, b):
    if not b: return None
    seat = False; w = 0
    for i, r in enumerate(b.rs, 1):
        w += r > 0
        if i >= 4 and w / i >= .75: seat = True
        elif w / i < .5: seat = False
    return seat and b.sum
def ranks(m, s, x, b):
    if not b or b.n < 3: return None
    Q = [q for q in m.T.values() if q.n >= 3]; r = lambda q: sum(z.sum > q.sum for z in Q) + sum(z.wr > q.wr for z in Q); return r(b) <= min(map(r, Q)) and b.sum
def twohalf(m, s, x, b):
    if not b or b.n < 4: return None
    r = b.rs; h = len(r) // 2; v = min(sum(r[:h]) / h, sum(r[h:]) / (len(r) - h)); return v > 5 and v
def hugewin(m, s, x, b): return b and any(r >= 30 for r in b.rs) and b.last > 0 and b.sum
def oneloss(m, s, x, b): return b and b.n >= 3 and b.n - b.w == 1 and b.last <= 0 and b.sum > 10 and b.sum
def compl(m, s, x, b):
    los = [y for q in PAIR if q in m.T for y in m.T[q].tr if y.r <= 0]
    if not los or not b: return None
    c = [y.r for y in b.tr if any(y.i < l.o and y.o > l.i for l in los)]; return bool(c) and min(c) > 5 and sum(c)
MECHS = []
def add(name, how, pair=None, join=None, maxj=99): MECHS.append(dict(name=name, how=how, make=policy2(join=join, pair=pair, maxj=maxj)))
R = "The live pair trades only while "
# A. when a pair book is thrown out, from its own paper day
add("pair leaves once up 10", "The live pair trades as usual until its own finished paper trades today add up to +10 % or more; then it leaves for the day.", L10)
add("two strikes", "Each pair book leaves for the day after its second losing paper trade.", lambda m,s,x,b: not b or b.n-b.w<2)
add("out below -15", "A pair book sits out while its paper day is at -15 % or worse.", lambda m,s,x,b: not b or b.sum>-15)
add("sit out after a win", "A pair book sits out after a winning paper trade and returns after its next losing one.", lambda m,s,x,b: not b or b.last<=0)
add("not in bottom third", "A pair book sits out while it ranks in the bottom third of all books by today's profit.", notbottom)
add("first two only", "The pair stops after its first two finished paper trades of the day, counted together.", lambda m,s,x,b: sum(m.T[q].n for q in PAIR if q in m.T)<2)
add("one hour rest", "A pair book rests for 60 minutes after a losing paper trade.", lambda m,s,x,b: not b or b.last>0 or s.t-b.tr[-1].o>3600)
add("parole", "A pair book that loses returns only after it wins again on paper.", lambda m,s,x,b: not b or b.last>0)
# B. when the pair is held back, from how the whole field's finished trades went today
add("other side losing", R+"fewer than 43 % of today's finished paper trades on the opposite side (calls against puts) have won.", opp43)
add("side with better average", R+"finished paper trades on its side average more today than those on the opposite side.", sideavg)
add("few books ahead on other side", R+"under 35 % of the books that traded the opposite side today are in profit on it.", oppbooks)
add("crowd not already rich", R+"no more than 60 % of all books are in profit today.", lambda m,s,x,b: not m.T or sum(q.sum>0 for q in m.T.values())/len(m.T)<=.6)
add("side ahead last 30 min", R+"its side's win share over the last 30 minutes is at least the opposite side's.", lambda m,s,x,b: N(same(m,x,s.t-1800),50)>=N(opp(m,x,s.t-1800),0))
add("last ten on this side", R+"at least five of the last ten finished paper trades on its side won.", lambda m,s,x,b: N(share(seq(m,x,10)),50)>=50)
add("leaders still winning", R+"at least six of today's top ten books won their latest trade.", ledlast)
add("leaders won on this side", R+"at least half of the top ten books' winning trades today were on its side.", ledside)
add("field not cooling", R+"the whole field's win share of the last 30 minutes is no more than 3 points under that of the earlier day.", warming)
add("top book kept its gains", R+"the book with today's highest peak (20 % or more) still holds at least 60 % of that peak.", giveback)
add("last big winner's side", R+"the most recent paper trade that made 15 % or more was on its side.", lambda m,s,x,b: next((y.rr==x.rr for y in reversed(m.done) if y.r>=15),True))
add("side not on five losses", "The pair skips a signal when the last five finished paper trades on its side all lost.", lambda m,s,x,b: len(seq(m,x,5))<5 or max(seq(m,x,5))>0)
add("side ahead most half hours", R+"its side had the better win share in at least half of the last three half-hours.", stable)
# C. one joiner trade a day beside the pair
J = "The pair trades as usual; one extra trade a day is allowed from "
def one(n, h, f): add(n, J+h, None, f, 1)
one("steady winner", "a book with 3 or more trades whose average profit is large against its own ups and downs (average / (spread + 3) x root of trades above 1.7).", lambda m,s,x,b: tst(b,1.7))
one("second trade of a strong start", "a book whose only trade so far today made 15 % or more.", second)
one("owner: up 80 joins", "a book that is up 80 % or more today; it loses the seat when it falls under 80 %.", up80)
one("top five for an hour", "a book that was in the top five by profit at each of the last three half-hour marks (from 10:45).", persist)
one("clear leader", "the day's top book when its profit is at least 1.5 times the second book's.", gapone)
one("small losses only", "a book with 3 or more trades, over +10 % today, whose worst trade lost less than 6 %.", gentle)
one("knock-out", "the survivors of a knock-out: from 10:15 the poorer half of the books is dropped every half hour, never below three.", cut)
one("cautious win share", "the two books with the best win share after a deduction for few trades (0.5 / root of trades), once 50 trades have finished.", ucb)
one("two wins on the same side", "a book that has won every one of 2 or more trades today on the side it now signals.", sidebook)
one("fastest climber", "the three books that climbed most places in the profit table over 30 minutes.", climb)
one("wins three times losses", "a book with 3 or more trades whose gains are over three times its losses.", pf)
one("comeback", "a book that was down 20 % or more today and is now in profit.", comeback)
one("new high after a dip", "a book with 4 or more trades at its best profit of the day after having been under -10 %.", newhigh)
one("due a win", "a book that has lost all of its 3 or more trades today, the poorest first.", laggard)
one("in at 75, out at 50", "a book that reached 75 % wins on 4 or more trades; it keeps the seat until it drops under 50 %.", hyst)
one("best on both tables", "the book with the best combined place for profit and win share, 3 trades or more.", ranks)
one("good in both halves", "a book with 4 or more trades averaging over 5 % in both the first and second half of them.", twohalf)
one("had a 30 % winner", "a book with a trade of 30 % or more today whose latest trade also won.", hugewin)
one("forgive first loss", "a book over +10 % today on 3 or more trades that has just taken its first loss.", oneloss)
one("won while the pair lost", "a book whose trades overlapping the pair's losing trades today all made over 5 %.", compl)
# D. the owner's own rules, no daily limit
add("owner: top two at 10:00", "At 10:00 the top two books by profit with 75 % wins on 2 or more trades join the pair; each leaves under 75 % unless it is up 80 %.", None, top2)
add("owner: 75 % after 10:15", "From 10:15 any book with 4 or more trades and 75 % wins trades beside the pair and leaves under 75 %.", None, o75)
# E. combinations (7)
lj = lambda f: (lambda m,s,x,b: L10(m) and f(m,s,x,b))
both = lambda f: (lambda m,s,x,b: L10(m) and f(m,s,x,b))
add("up-10 leave + top-five joiner", "Everyone stops once the pair's paper day is +10 %; before that one trade a day from a book in the top five at three half-hour marks.", L10, lj(persist), 1)
add("up-10 leave + other side losing", "The pair leaves once up 10 % and trades only while under 43 % of opposite-side paper trades have won.", both(opp43))
add("up-10 leave + other side + top-five", "The pair leaves once up 10 % and trades only while under 43 % of opposite-side trades won; one top-five joiner trade a day before the leave.", both(opp43), lj(persist), 1)
add("up-10 leave + better side + top-five", "The pair leaves once up 10 % and trades only on the side with the better average today; one top-five joiner trade a day before the leave.", both(sideavg), lj(persist), 1)
add("up-10 leave + steady winner", "The pair leaves once up 10 %; one trade a day from a steady winner is allowed at any time.", L10, lambda m,s,x,b: tst(b,1.7), 1)
add("up-10 leave + top book kept gains", "The pair leaves once up 10 % and trades only while the book with the highest peak holds 60 % of it.", both(giveback))
add("other side losing + steady winner", "The pair trades only while under 43 % of opposite-side trades won; one trade a day from a steady winner is allowed.", opp43, lambda m,s,x,b: tst(b,1.7), 1)
