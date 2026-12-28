# The fast visit finder against a slow one written separately, second reading of the rules, on made-up prices.
from lib16 import *
def slow(X,b,h,l,c,U,n,ttl=None,born=None,last=None,first_only=False):
    out=[]; state=0; alive=born+ttl if ttl else 10**9; last=n-31 if last is None else last; t=b
    while t<n:
        if state==0:
            if abs(c[t]-X)>=U[t]: state=1 if c[t]>X else -1
            t+=1; continue
        touched=l[t]<=X if state>0 else h[t]>=X
        if not touched: t+=1; continue
        if t>alive or t>last: return out
        s=state; u=U[t]; o=2; e=min(t+60,n-1); r=e
        for q in range(t,e+1):
            broke=(l[q]<=X-u) if s>0 else (h[q]>=X+u); held=(h[q]>=X+u) if s>0 else (l[q]<=X-u)
            if q==t: held=(not broke) and ((c[q]-X)*s>=u)
            if broke and held: r=q; break
            if broke: o=0; r=q; break
            if held: o=1; r=q; break
        out.append((t,s,o,r)); alive=r+ttl if ttl else alive; state=0; t=r
        if first_only: return out
    return out
rng=np.random.default_rng(1); bad=tot=0
for z in range(1500):
    n=375; c=25000+np.cumsum(rng.normal(0,6,n)); o=np.r_[c[0],c[:-1]]; h=np.maximum(o,c)+rng.exponential(2,n); l=np.minimum(o,c)-rng.exponential(2,n); U=np.repeat(rng.uniform(8,20,25),15)
    X=rng.choice([c[rng.integers(0,n)],round(c[50]/50)*50]); b=int(rng.integers(0,60)); kw=dict(ttl=45,born=b) if z%3==0 else {}
    a,s=[v[:4] for v in Day([X],h,l,c,U).visits(0,b,**kw)],slow(X,b,h,l,c,U,n,**kw); tot+=len(s); bad+=a!=s
print("made-up days 1500, visits",tot,"days on which the two disagree",bad)
