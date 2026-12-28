from lib14 import *
P={'P2':['apex_edge','spot_orb45'],'L3':['c20_9y','spot_orb45','apex_edge'],'C5':['c20_9y','c20_9s','c20_9v','c20_9x','c20_9t']}
import sys as _s
def px(D,k,s,w):       # first positive bid/ask from second s
    a=(D.bid if w=='b' else D.ask)[k]
    while s<B.N-1 and not a[s]>0: s+=1
    return a[s],s
def walk(D,tr,pool,mode=None,x=None,cand=None):
    """tr: that day's trades of the pool. returns [(t_in,t_out,cost,kind,key,book)]"""
    pr={b:i for i,b in enumerate(pool)}; tr=tr.assign(p=tr.book.map(pr)).sort_values(['t_in','p']); L=list(tr.itertuples()); out=[]; free=-1.; i=0; used=set()
    # same-tick ties: priority first (0.9 s window is one engine step)
    C=list((cand if cand is not None else tr).itertuples())
    def late(f,until):
        c=[r for r in C if r.Index not in used and r.t_in<f<r.t_out-20 and f-r.t_in<=x*60 and r.key in D.ix and r.ask>0]
        best=None
        for r in c:
            k=D.ix[r.key]; a=int(f)+1-D.base; b=int(min(until,r.t_in+x*60,r.t_out-20))-D.base
            if b<=a: continue
            w=np.flatnonzero((D.ask[k,a:b]>0)&(D.ask[k,a:b]<=r.ask))
            if len(w) and (best is None or a+w[0]<best[0]): best=(a+w[0],r)
        return best
    while True:
        while i<len(L) and L[i].t_in<=free: i+=1
        nxt=L[i].t_in if i<len(L) else 1e18
        if mode=='late' and free>0:
            j=late(free,min(nxt-2,D.base+B.N-3))
            if j:
                s,r=j; k=D.ix[r.key]; a,s1=px(D,k,s+1,'a'); so=max(int(r.t_out)-D.base,s1+1); b,s2=px(D,k,so,'b'); used.add(r.Index)
                out.append((D.base+s1,D.base+s2,(b/a-1)*100-B.FEES,'late',r.key,r.book)); free=float(D.base+s2); continue
        if i>=len(L): break
        r=L[i]; i+=1; used.add(r.Index); te,c,kd=r.t_out,r.cost,'own'
        if mode=='switch':
            S=L[i:] if cand is None else [q for q in C if q.t_in>r.t_in]
            for q in sorted(S,key=lambda q:q.t_in):
                if q.t_in>=te-1: break
                if q.rr==r.rr or q.t_in<=r.t_in+1 or r.key not in D.ix or not r.ask>0: continue
                b,_s=px(D,D.ix[r.key],int(q.t_in)-D.base,'b')
                if x=='losing' and b>=r.ask: continue
                out.append((r.t_in,q.t_in,(b/r.ask-1)*100-B.FEES,'cut',r.key,r.book)); used.add(q.Index)
                out.append((q.t_in,q.t_out,q.cost,'new',q.key,q.book)); free=q.t_out; kd=None; break
            if kd is None: continue
        if mode in('last','first') and r.key in D.ix and r.ask>0:
            sib=[q for q in L if q.key==r.key and q.Index!=r.Index]
            if mode=='last':
                ch=True
                while ch:
                    ch=False
                    for q in sib:
                        if q.t_in<=te and q.t_out>te+1: te=q.t_out; ch=True
            else:
                z=[q.t_out for q in sib if q.t_in<=te and q.t_out>r.t_in+1 and q.t_out<te-1]; te=min(z) if z else te
            if te!=r.t_out: b,_s=px(D,D.ix[r.key],int(te)-D.base,'b'); c=(b/r.ask-1)*100-B.FEES; kd=mode
        out.append((r.t_in,te,c,kd,r.key,r.book)); free=te
    return out
def run(days,t,pool,mode=None,x=None,cand=None):
    R=[]
    for d in days:
        D=B.day(d); tr=t[(t.day==d)&t.book.isin(pool)]; c=None
        if cand is not None: c=t[(t.day==d)&t.book.isin(cand)]
        if len(tr): R+=[(d,)+o for o in walk(D,tr,pool,mode,x,c)]
    return pd.DataFrame(R,columns='day t_in t_out cost kind key book'.split()).assign(peak_bid=0.)
