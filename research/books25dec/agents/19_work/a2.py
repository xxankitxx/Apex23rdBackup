from core import *; import sys; rng=np.random.default_rng(19)
def stats(X,name,skip=(),show=True):
    b=X['today']; D=[d for d in sorted(b) if d not in skip]; B=np.array([b[d][0] for d in D]); n=len(D); I=rng.integers(0,n,(10000,n)); odd=np.arange(n)%2==0; h=np.arange(n)<n//2; res={}
    print(f'\n== {name}: {n} days'); flips=rng.choice([-1,1],(10000,n)); Z={}
    for k in RULES:
        v=np.array([X[k][d][0] for d in D]); T=[t for d in D for t in X[k][d][1]]; c=v-B; bt={(d,t['id']):t['net'] for d in D for t in b[d][1]}; kt={(d,t['id']):t['net'] for d in D for t in X[k][d][1]}
        big=[(q,x) for q,x in bt.items() if x>=15]; cut=[(q,x,kt.get(q)) for q,x in big if kt.get(q,-99)<x-1]; s=c[I].sum(1); lo,hi=np.percentile(s,[2.5,97.5]); O=[t for t in T if t['book']=='O']
        ld=(v<0).sum(); dl=((v<0).astype(int)-(B<0).astype(int)); ls=np.percentile(dl[I].sum(1),[2.5,97.5])
        z=c.sum()/np.sqrt((c**2).sum()) if (c!=0).any() else 0; Z[k]=z; p1=np.mean((flips*c).sum(1)>=c.sum()) if (c!=0).any() else 1
        up=((v>=0)&(B<0)).sum(); dn=((v<0)&(B>=0)).sum()
        print(f"{k:10} trades {len(T)} lost {sum(t['net']<0 for t in T)} (OR {sum(t['net']<0 for t in O)}/{len(O)}) avg {np.mean([t['net'] for t in T]):+.2f} | losing days {ld} (rescued {up}, spoiled {dn}; range {ls[0]:+.0f} to {ls[1]:+.0f}) | sum Rs {v.sum():+,.0f} change {c.sum():+,.0f} ({lo:+,.0f} to {hi:+,.0f}) | worst {v.min():,.0f} | +15 wins cut/gone {len(cut)}/{len(big)} | halves {c[h].sum():+,.0f} {c[~h].sum():+,.0f} odd/even {c[odd].sum():+,.0f} {c[~odd].sum():+,.0f} | days changed {(abs(c)>1).sum()} | one-rule chance {p1:.3f} of 56: {1-(1-p1)**56:.2f}")
    C=np.array([[X[k][d][0]-X['today'][d][0] for d in D] for k in RULES if k!='today']); sd=np.sqrt((C**2).sum(1)); sd[sd==0]=1; mx=((C@flips.T)/sd[:,None]).max(0); best=max(Z,key=Z.get); print('best of eleven by strength:',best,'%.2f'%Z[best],'chance of as good a best by luck %.3f'%np.mean(mx>=Z[best]))
    return D
if __name__=='__main__':
    a=sys.argv[1]
    if a=='live':
        L=live(); stats(L,'LIVE from 28 Oct'); stats(L,'LIVE from 28 Oct without 8 Dec',('2026-12-08',)); stats(L,'LIVE from 9 Nov',[d for d in L['today'] if d<'2026-11-09'])
        stats(live(lag=0),'LIVE buy at the ask of the fill second')
    else:
        for m in a.split(','): X=two('hist',m); pickle.dump(X,open(f'two_{m}.pkl','wb')); stats(X,'TWO YEARS fill='+m)
