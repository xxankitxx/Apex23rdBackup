"""what the at-the-money option itself does after each signal: middle price, and net after costs. all signals (fill 1 s later) and real trades"""
from lib import *
R=pd.read_csv(W+'data/real.csv'); rng=np.random.default_rng(3); H=[60,300,900,1800]; P=[]
for d in Q.DAYS:
    S=pd.read_csv(W+f'data/sig_{d}.csv'); L=lab(d); C={}
    q=L.q
    for src,X in(('all',S.assign(book=S.name,strike=np.nan,i=S.i+1)),('real',R[R.day==d]),('rnd',S.assign(book=S.name,strike=np.nan,i=rng.integers(600,19800 if L.dte0 else END-120,len(S))))):
        for r in X[['book','i','dir','strike']].itertuples():
            i=int(r.i); k=int(r.strike) if r.strike==r.strike else int(round(L.fwd[i]/50)*50)
            if i>END-60 or k not in L.K: continue
            b,a=q(k,r.dir); 
            if not(b[i]>0 and L.ok(i,a)): continue
            o=dict(day=d,src=src,book=r.book,prem=a[i],be=(a[i]-b[i])/a[i]*100+.3)
            for h in H: j=min(i+h,END); o[f'm{h//60}']=((b[j]+a[j])/(b[i]+a[i])-1)*100 if b[j]>0 else np.nan; o[f'n{h//60}']=(b[j]/a[i]-1)*100-.3 if b[j]>0 else np.nan
            P.append(o)
P=pd.DataFrame(P); P.to_pickle(W+'data/q1.pkl')
for (s,b),g in P.groupby(['src','book']):
    dd=g.groupby('day'); t=[]
    for h in(1,5,15,30):
        a=dd[f'm{h}'].sum().values; n=dd[f'm{h}'].count().values; k=rng.integers(0,len(a),(1500,len(a))); m=a[k].sum(1)/n[k].sum(1); t.append(f"{h}m {g[f'm{h}'].mean():+.2f} ({np.percentile(m,5):+.2f},{np.percentile(m,95):+.2f}) net {g[f'n{h}'].mean():+.2f}")
    print(f"{s:5}{b:18}{len(g):6} cost {g.be.mean():.2f} |",' | '.join(t))
