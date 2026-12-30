from core import *
from b1 import *
from b1 import C as OLD
from b2 import N
C=[]
def P(n,f=None,**k): C.append((n,policy2(pair=f,**k)))
def seq(m,x,k=10,same=True): return [y.r for y in m.done if (y.rr==x.rr)==same][-k:]
P('last10 opp<=40',lambda m,s,x,b:N(share(seq(m,x,10,False)),0)<=40)
P('last20 opp<=40',lambda m,s,x,b:N(share(seq(m,x,20,False)),0)<=40)
P('last big winner this side',lambda m,s,x,b:next((y.rr==x.rr for y in reversed(m.done) if y.r>=15),True))
P('last 5 this side not all lost',lambda m,s,x,b:len(seq(m,x,5))<5 or max(seq(m,x,5))>0)
P('side avg better',lambda m,s,x,b:(lambda a,o:len(a)<5 or len(o)<5 or sum(a)/len(a)>sum(o)/len(o))(seq(m,x,9999),seq(m,x,9999,False)))
def dec2(m,s,x,b):
    a=[(y.rr==x.rr,.5**((s.t-y.o)/1200)*(y.r>0),.5**((s.t-y.o)/1200)) for y in m.done]
    f=lambda z:(5*.43+sum(w for q,w,_ in a if q==z))/(5+sum(v for q,_,v in a if q==z))
    return f(False)<.43
P('decayed opp<43',dec2)
def stable(m,s,x,b):
    r=[]
    for u in (0,1800,3600):
        A,O=[share([y.r for y in m.done if (y.rr==x.rr)==q and s.t-u-1800<y.o<=s.t-u]) for q in (True,False)]
        if A is not None and O is not None: r.append(A>=O)
    return len(r)<2 or sum(r)*2>=len(r)
P('side ahead most of 3 half hours',stable)
def warming(m,s,x,b):
    a=share([y.r for y in m.done if y.o>s.t-1800]); o=share([y.r for y in m.done if y.o<=s.t-1800]); return a is None or o is None or a>=o-3
P('field not cooling',warming)
def giveback(m,s,x,b):
    L=m.top(lambda q:q.hi); return not L or L[0].hi<30 or L[0].sum>=.6*L[0].hi
P('top book not given back',giveback)
def medbook(m,s,x,b): v=[q.sum for q in m.T.values()]; return len(v)<10 or st.median(v)<=3
P('median book not up >3',medbook)
P('median book <=0',lambda m,s,x,b:(lambda v:len(v)<10 or st.median(v)<=0)([q.sum for q in m.T.values()]))
P('field all avg<1',lambda m,s,x,b:len(m.done)<10 or sum(y.r for y in m.done)/len(m.done)<1)
def swap(m,s,x,b): L=m.top(lambda q:q.sum,None,lambda q:q.n>=2)[:1]; return any(m.T[q].last<=0 for q in PAIR if q in m.T) and L and L[0].name==x.book
P('pair loser yields seat to leader',lambda m,s,x,b:not b or b.last>0 or b.n==0,join=swap,maxj=2)
def silent(m,s,x,b):
    last=s.mine[-1].o if s.mine else 0; return s.t-last>5400 and tst(b,1.3)
def tst(b,th):
    if not b or b.n<3: return None
    v=b.avg/(st.stdev(b.rs)+3)*math.sqrt(b.n); return v>th and v
P('fill silence 90m',join=silent)
P('fill silence 90m max1',join=silent,maxj=1)
for th in (1.3,1.5,2.0,2.3): P(f'one tstat {th}',join=lambda m,s,x,b,th=th:tst(b,th),maxj=1)
P('two tstat 1.7',join=lambda m,s,x,b:tst(b,1.7),maxj=2)
P('one tstat, side opp<43',join=lambda m,s,x,b:N(opp(m,x),0)<43 and tst(b,1.7),maxj=1)
P('one tstat, not after up10',join=lambda m,s,x,b:s.pnl<10 and tst(b,1.7),maxj=1)
P('all signals opp43 + tstat',lambda m,s,x,b:N(opp(m,x),0)<43,join=lambda m,s,x,b:N(opp(m,x),0)<43 and tst(b,1.7),maxj=1)
P('leave up8 + tstat',lambda m,s,x,b:pairsum(m)<8,join=lambda m,s,x,b:pairsum(m)<8 and tst(b,1.7),maxj=1)
P('leave up8 + tstat always',lambda m,s,x,b:pairsum(m)<8,join=lambda m,s,x,b:tst(b,1.7),maxj=1)
for q in (40,43,46): P(f'leave up8 opp{q} + tstat',lambda m,s,x,b,q=q:pairsum(m)<8 and N(opp(m,x),0)<q,join=lambda m,s,x,b:pairsum(m)<8 and tst(b,1.7),maxj=1)
P('leave up8 opp43',lambda m,s,x,b:pairsum(m)<8 and N(opp(m,x),0)<43)
P('leave up8 opp43 + second',lambda m,s,x,b:pairsum(m)<8 and N(opp(m,x),0)<43,join=lambda m,s,x,b:pairsum(m)<8 and second(m,s,x,b),maxj=1)
P('leave up8 half-books60',lambda m,s,x,b:pairsum(m)<8 and (not m.T or sum(q.sum>0 for q in m.T.values())/len(m.T)<=.6))
done='second tstat up80 leader top2'.split()
for n,f in OLD:
    if n not in done: P(f'one joiner: {n}',join=f,maxj=1)
