from lib import *
T=pd.read_pickle('T.pkl'); r=np.random.default_rng(1)
z=T[T.book=='futures_only']; a=z[z.tr30>=20].c; b=z[~(z.tr30>=20)].c
c=T[T.book=='ch_break']; q=c.why2.astype(str).str.extract(r'rent ([\d.]+)')[0].astype(float); y=T[(T.book=='c20_9y')&(T.dte>0)].c
print('sd: trend kept %.1f other %.1f; rent kept %.1f; leader normal %.1f'%(a.std(),b.std(),c.c[q>=1.5].std(),y.std())); print('a day: trend kept %.1f, rent %.1f'%((z.tr30>=20).sum()/46,(q>=1.5).sum()/21))
for n in (100,150,200):                       # chance of passing if the true gain is 0, +1, +2 a trade
    s=a.values-a.mean(); print(n,{t:round(np.mean([(lambda x:(x.mean()>=1.)and((x.sum()-np.sort(x)[-2:].sum())/(n-2)>0))(r.choice(s,n)+t) for _ in range(4000)]),2) for t in (-.5,0,1,2)})
s=c.c[q>=1.5].values; s=s-s.mean()
for n in (60,100): print('rent',n,{t:round(np.mean([(lambda x:(x.mean()>=1.)and((x.sum()-np.sort(x)[-2:].sum())/(n-2)>0))(r.choice(s,n)+t) for _ in range(4000)]),2) for t in (-.5,0,1,2)})
print(a.groupby(z.day).size().describe())
