from core import *
from b1 import second, tstat, up80, leader, top2, perfect, gapone, laggard
N=lambda v,d: d if v is None else v
C=[]
def P(n,f,**k): C.append((n,policy2(pair=f,**k)))
for q in (37,40,43,46,50): P(f'opp<{q}',lambda m,s,x,b,q=q:N(opp(m,x),0)<q)
for q in (0,10): P(f'same-opp>{q}',lambda m,s,x,b,q=q:N(same(m,x),50)-N(opp(m,x),0)>q)
for q in (5,8,10,12,15,20): P(f'pair leaves once up {q}',lambda m,s,x,b,q=q:pairsum(m)<q)
P('member leaves after own win',lambda m,s,x,b:not b or b.w==0)
P('member leaves up 10',lambda m,s,x,b:not b or b.sum<10)
P('member out after 1 loss',lambda m,s,x,b:not b or b.w==b.n)
P('member out after 2 losses',lambda m,s,x,b:not b or b.n-b.w<2)
P('rest 60 after loss',lambda m,s,x,b:not b or b.last>0 or s.t-b.tr[-1].o>3600)
P('parole last must win',lambda m,s,x,b:not b or b.last>0)
P('last must lose',lambda m,s,x,b:not b or b.last<=0)
P('out below -15',lambda m,s,x,b:not b or b.sum>-15)
def rankfrac(m,s,x,b): L=[q.name for q in m.top(lambda q:q.sum)]; return not b or L.index(b.name)/len(L)<.67
P('not bottom third',rankfrac)
def led10(m,s,x,b):
    L=m.top(lambda q:q.sum)[:10]; r=[y.rr==x.rr for q in L for y in q.tr if y.r>0]; return len(r)<5 or sum(r)/len(r)>=.5
P('leaders won on this side',led10)
def ledlast(m,s,x,b):
    L=m.top(lambda q:q.sum)[:10]; return len(L)<10 or sum(q.last>0 for q in L)>=6
P('leaders latest trades won',ledlast)
P('first 2 pair trades',lambda m,s,x,b:sum(m.T[q].n for q in PAIR if q in m.T)<2)
P('first 3 pair trades',lambda m,s,x,b:sum(m.T[q].n for q in PAIR if q in m.T)<3)
P('last10 same>=50',lambda m,s,x,b:N(share([y.r for y in m.done if y.rr==x.rr][-10:]),50)>=50)
P('30m same>opp',lambda m,s,x,b:N(same(m,x,s.t-1800),50)>=N(opp(m,x,s.t-1800),0))
P('60m opp<43',lambda m,s,x,b:N(opp(m,x,s.t-3600),0)<43)
P('half books in profit not >60',lambda m,s,x,b:not m.T or sum(q.sum>0 for q in m.T.values())/len(m.T)<=.6)
P('opp avg<0',lambda m,s,x,b:(lambda r:len(r)<5 or sum(r)/len(r)<0)([y.r for y in m.done if y.rr!=x.rr]))
def oppbooks(m,s,x,b):
    d={}
    for y in m.done:
        if y.rr!=x.rr: d[y.book]=d.get(y.book,0)+y.r
    return len(d)<5 or sum(v>0 for v in d.values())/len(d)<.4
P('few books ahead on other side',oppbooks)
P('A: opp43+up10',lambda m,s,x,b:N(opp(m,x),0)<43 and pairsum(m)<10)
g=lambda m,s,x,b:N(opp(m,x),0)<43
for n,f in dict(second=second,tstat=tstat,up80=up80,leader=leader,top2=top2,perfect=perfect,gapone=gapone,laggard=laggard).items():
    P(f'opp43 + one joiner {n}',g,join=f,maxj=1)
    P(f'one joiner {n}',None,join=f,maxj=1)
    P(f'one joiner while pair<=0 {n}',None,join=lambda m,s,x,b,f=f:pairsum(m)<=0 and f(m,s,x,b),maxj=1)
