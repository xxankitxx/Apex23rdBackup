from core import *
from b1 import second, persist, gapone, cut, gentle
from b2 import N, oppbooks
from b3 import seq, tst, giveback, warming
C=[]
def P(n,f=None,**k): C.append((n,policy2(pair=f,**k)))
def sav(mg):
    def f(m,s,x,b):
        a,o=seq(m,x,9999),seq(m,x,9999,False); return len(a)<5 or len(o)<5 or sum(a)/len(a)>sum(o)/len(o)+mg
    return f
for g in (-1,1,2,3): P(f'side avg margin {g}',sav(g))
def obk(q):
    def f(m,s,x,b):
        d={}
        for y in m.done:
            if y.rr!=x.rr: d[y.book]=d.get(y.book,0)+y.r
        return len(d)<5 or sum(v>0 for v in d.values())/len(d)<q
    return f
for q in (.3,.35,.45,.5): P(f'opp books ahead <{q}',obk(q))
hb=lambda q:lambda m,s,x,b:not m.T or sum(z.sum>0 for z in m.T.values())/len(m.T)<=q
for q in (.5,.55,.65,.7): P(f'half books {q}',hb(q))
for a,h in ((30,.5),(30,.75),(20,.6),(50,.6)): P(f'giveback {a} {h}',lambda m,s,x,b,a=a,h=h:(lambda L:not L or L[0].hi<a or L[0].sum>=h*L[0].hi)(m.top(lambda q:q.hi)))
lv=lambda m:pairsum(m)<10
o43=lambda m,s,x,b:N(opp(m,x),0)<43
P('L10+opp43',lambda m,s,x,b:lv(m) and o43(m,s,x,b))
P('L10+opp43+second',lambda m,s,x,b:lv(m) and o43(m,s,x,b),join=lambda m,s,x,b:lv(m) and second(m,s,x,b),maxj=1)
P('L10+tstat',lambda m,s,x,b:lv(m),join=lambda m,s,x,b:tst(b,1.7),maxj=1)
P('L10+sideavg',lambda m,s,x,b:lv(m) and sav(0)(m,s,x,b))
P('L10+obk',lambda m,s,x,b:lv(m) and obk(.4)(m,s,x,b))
P('L10+giveback',lambda m,s,x,b:lv(m) and giveback(m,s,x,b))
P('L10+persist',lambda m,s,x,b:lv(m),join=lambda m,s,x,b:lv(m) and persist(m,s,x,b),maxj=1)
P('L10+second',lambda m,s,x,b:lv(m),join=lambda m,s,x,b:lv(m) and second(m,s,x,b),maxj=1)
P('account stop +10 (compare)',stop=lambda m,s:s.pnl>=8)
def swap(m,s,x,b):
    L=m.top(lambda q:q.sum,None,lambda q:q.n>=2 and q.name not in PAIR)[:1]; return any(m.T[q].last<=0 for q in PAIR if q in m.T) and bool(L) and L[0].name==x.book
P('loser yields seat to leader',lambda m,s,x,b:not b or b.last>0,join=swap,maxj=2)
def compl(m,s,x,b):
    los=[y for q in PAIR if q in m.T for y in m.T[q].tr if y.r<=0]
    if not los or not b: return None
    c=[y.r for y in b.tr if any(y.i<l.o and y.o>l.i for l in los)]; return bool(c) and min(c)>5 and sum(c)
P('won while pair lost',join=compl,maxj=1)
def hyst(m,s,x,b):
    if not b: return None
    seat=False;w=0
    for i,r in enumerate(b.rs,1):
        w+=r>0
        if i>=4 and w/i>=.75: seat=True
        elif w/i<.5: seat=False
    return seat and b.sum
P('in at 75 out at 50',join=hyst,maxj=1)
def ranks(m,s,x,b):
    if not b or b.n<3: return None
    Q=[q for q in m.T.values() if q.n>=3]
    r=lambda q:sum(z.sum>q.sum for z in Q)+sum(z.wr>q.wr for z in Q); return r(b)<=min(map(r,Q)) and b.sum
P('rank sum best',join=ranks,maxj=1)
def twohalf(m,s,x,b):
    if not b or b.n<4: return None
    r=b.rs;h=len(r)//2; a,c=sum(r[:h])/h,sum(r[h:])/(len(r)-h); return min(a,c)>5 and min(a,c)
P('both halves of its day',join=twohalf,maxj=1)
def permin(m,s,x,b):
    if not b or b.n<3: return None
    f=lambda q:q.sum/max(5,sum(y.o-y.i for y in q.tr)/60); return f(b)>=max(f(q) for q in m.T.values() if q.n>=3) and f(b)
P('most per minute held',join=permin,maxj=1)
def hugewin(m,s,x,b): return b and any(r>=30 for r in b.rs) and b.last>0 and b.sum
P('had a 30 winner, last won',join=hugewin,maxj=1)
def oneloss(m,s,x,b): return b and b.n>=3 and b.n-b.w==1 and b.last<=0 and b.sum>10 and b.sum
P('forgive the first loss',join=oneloss,maxj=1)
def late(m,s,x,b): return b and b.n>=2 and b.w==b.n and b.tr[0].i>5400 and b.sum
P('late starter unbeaten',join=late,maxj=1)
