import sys; sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/shadow30/agents/02_work']
from lib import *
def xs(L,S,i,a=120):
    """% the option rose in `a` s beyond delta x Nifty; delta fitted on the 15 minutes before"""
    a0=max(10,i-900)
    if i-a<a0+90: return 0.
    x=S[a0:i-a]-S[a0-10:i-a-10]; y=L[a0:i-a]-L[a0-10:i-a-10]; m=np.isfinite(x)&np.isfinite(y); v=(x[m]**2).sum()
    if m.sum()<60 or v<=0: return 0.
    z=((L[i]-L[i-a])-(x[m]*y[m]).sum()/v*(S[i]-S[i-a]))/L[i]*100; return float(z) if np.isfinite(z) else 0.
def deeper(d,p,b,sg,P):
    K,rr,q=p
    for _ in range(3):
        if q[1][b]>=P: break
        n=d.px(K-50*sg,rr)
        if n is None or not np.isfinite(n[1][b]): break
        K,q=K-50*sg,n
    return K,rr,q
def one(d,i,sg,hi,lo,P=None,lev=None,cuts=(5,10,15)):
    """ORB trade: signal second i, bought i+1. Result with today's exits, and with each false-break cut"""
    p=pick(d,i,sg)
    if p is None: return None
    b=i+1
    if P: p=deeper(d,p,b,sg,P)
    K,rr,q=p; T=tgt(d,b,sg,hi,lo); far=lo if sg>0 else hi
    if (d.S[b]-far)*sg<=20: far=d.S[b]-sg*200
    lev=(hi if sg>0 else lo) if lev is None else lev; j,w=orbexit(d,q,b,sg,far,T); f=lambda j:float((q[2][min(j+1,len(q[2])-1)]/q[1][b]-1)*100-d.cost)
    o=dict(day=d.day,t_in=b,t_out=j+1,sg=sg,K=K,cost=f(j),why=w,ask=float(q[1][b]),peak_bid=float((np.nanmax(q[2][b:j+1])/q[1][b]-1)*100),n300=float((d.S[i]-d.S[max(0,i-300)])*sg),x120=xs(q[0],d.S,i),p60=float((q[0][i]/q[0][max(0,i-60)]-1)*100),zero=d.zero)
    up=np.fmax.accumulate(q[2][b:j+1])>=q[1][b]*1.01
    for c in cuts:
        x=f1(((d.S[b:j+1]-lev)*sg<=-c)&~up,b); o[f'c{c}']=o['cost'] if x is None else f(x); o[f'z{c}']=j+1 if x is None else x+1
    return o
def orb(d,hi,lo,P=None,keep=None,second=None,settle=None):
    S=d.S; i=OR; done=set(); out=[]
    ev=[]
    for sg,e in((1,hi),(-1,lo)):
        x=f1((S[OR:LAST]-e)*sg>0,OR)
        if x is None: continue
        if second:                                                 # after the first poke: back `second` points inside, then past the best price of the poke
            y=f1((S[x:LAST]-e)*sg<=-second,x)
            if y is None: continue
            bst=np.max(S[x:y]*sg); x=f1(S[y:LAST]*sg>bst,y)
            if x is None: continue
        ev.append((x,sg))
    free=0
    for x,sg in sorted(ev):
        e=hi if sg>0 else lo
        if x<free:                                                 # held: like the live book, signal when free and still outside
            z=f1((S[free:LAST]-e)*sg>0,free)
            if z is None: continue
            x=z
        if settle:
            p=pick(d,x,sg)
            if p is not None:
                L=p[2][0]; r=lambda t:(L[t]/L[max(0,t-60)]-1)*100
                if r(x)>settle:
                    t=next((t for t in range(x+1,x+181) if r(t)<3 and (S[t]-e)*sg>0),None)
                    if t is None: continue
                    x=t
        t=one(d,x,sg,hi,lo,P)
        if t is None: continue
        out.append(t); free=t['t_out']+1
    return out
class Live(Live):
    M=22320                                                        # the tape to 15:27, so FT trades end at 15:25
    def __init__(s,day): super().__init__(day); s.S=ff(s.D.spot)[900:900+s.M]
    def px(s,K,rr):
        if (K,rr) not in s.c:
            k=s.D.ix.get(f'NIFTY|OPT|{s.exp}|{int(K)}|{rr}'); s.c[(K,rr)]=None if k is None else tuple(ff(a[k])[900:900+s.M] for a in (s.D.ltp,s.D.ask,s.D.bid))
        return s.c[(K,rr)]
