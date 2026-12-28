"""signal match with live; what the future does after each signal; random times beside it"""
from lib import *
R=pd.read_csv(W+'data/real.csv'); days=[f[4:14] for f in sorted(os.listdir(W+'data')) if f.startswith('sig_')]; rng=np.random.default_rng(1)
H=[60,300,900,1800]; out=[]; mt=[]
for d in days:
    S=pd.read_csv(W+f'data/sig_{d}.csv'); L=lab(d); f=L.f
    for src,X in(('all signals',S.rename(columns={'name':'sn'})),('real trades',R[R.day==d].assign(sn=lambda x:x.book))):
        for n,g in X.groupby('sn'):
            g=g[(g.i>0)&(g.i<END-60)]; i=g.i.values+(1 if src=='all signals' else 0); s=g.dir.values
            for k in range(6):
                ii=i if k==0 else rng.integers(600,END-60,len(i))
                if not len(ii): continue
                o=dict(day=d,src=src,book=n,rnd=k>0,n=len(ii) if k<2 else 0)
                for h in H: o[h]=float(np.nansum((f[np.minimum(ii+h,END)]-f[ii])*s)) /(5 if k else 1)
                out.append(o)
    for b,n in BK.items():
        g=R[(R.day==d)&(R.book==b)]; s=S[S.name==n]
        for r in g.itertuples():
            z=s[(s.i-r.i).abs()<=3]; mt.append(dict(book=b,hit=len(z)>0,side=bool(len(z)) and z.dir.iloc[0]==r.dir))
o=pd.DataFrame(out); print('match with live trades within 3 s'); print(pd.DataFrame(mt).groupby('book').agg(['mean','size']).round(2).to_string())
o.to_csv(W+'data/q0.csv',index=False)
for src in o.src.unique():
    print(src)
    for b,g in o[o.src==src].groupby('book'):
        a=g[~g.rnd].groupby('day')[['n']+H].sum(); r=g[g.rnd].groupby('day')[H].sum().reindex(a.index).fillna(0); N=a.n.sum(); t=[]
        for h in H:
            k=rng.integers(0,len(a),(2000,len(a))); m=(a[h].values[k].sum(1)/a.n.values[k].sum(1)); t.append(f"{h//60}m {a[h].sum()/N:+.2f} ({np.percentile(m,5):+.2f} to {np.percentile(m,95):+.2f}) rnd {r[h].sum()/N:+.2f}")
        print(f"{b:18}{len(a):3} days {int(N):6} |",' | '.join(t))
