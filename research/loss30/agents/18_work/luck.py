"""Refusals against dropping the same number of trades at random INSIDE THE SAME DAY (2000 shuffles). Also a rough count of how many settings should look good by chance; and wait-1-to-5-s when the ask is dear against parity."""
from a import *
X,F=load(); BK=X[X.kind=='book'].set_index('trade'); Q=(.95,.9,.8); CU={q:cuts(X,q) for q in Q}
J=F[F.fam.notna()].drop_duplicates(['trade','fam']); J=J[J.trade.isin(BK.index)][['trade','fam']].join(BK,on='trade'); r=np.random.default_rng(9); O=[]
def pv(c,f,d,n=2000):
    """share of same-day random drops whose refused mean is as low; expected mean"""
    k=pd.DataFrame(dict(c=c,f=f,d=d)).groupby('d'); mu=var=0.; N=f.sum()
    if N<10: return np.nan,np.nan
    for _,g in k:
        m=int(g.f.sum()); n_=len(g)
        if m==0: continue
        mu+=m*g.c.mean(); var+=0 if n_<2 or m==n_ else m*(n_-m)/(n_-1)*g.c.var(ddof=0)
    from math import erf
    z=(c[f].sum()-mu)/max(var,1e-9)**.5; return .5*(1+erf(z/2**.5)),mu/N
for fam in [0]+sorted(NAM):
    for e in (True,False):
        j=J[(J.exp==e)&(J.fam==fam)] if fam else BK[BK.exp==e]
        for per in ('last30','early16'):
            x=j[j.period==per]
            for q in Q:
                for m in M:
                    f=(x[m]>=CU[q][m,e]).values; p,mu=pv(x.cost.values.astype(float),f,x.day.values); O.append((fam,e,per,m,q,int(f.sum()),x[f].cost.mean(),mu,p,int((x.cost.values[f]>0).sum()),x[f].day.nunique()))
O=pd.DataFrame(O,columns='fam exp per m q n refused blind p won days'.split()); P=O.pivot_table(index=['fam','exp','m','q'],columns='per',values=['n','refused','blind','p','won','days']); P.columns=[a+'_'+b[:1] for a,b in P.columns]; P=P.reset_index()
Z=P[(P.fam>0)&(P.n_l>=20)]; print('family settings with 20+ refusals',len(Z),'| p<.05',(Z.p_l<.05).sum(),'p<.01',(Z.p_l<.01).sum(),'| p>.95 (dear is BETTER)',(Z.p_l>.95).sum(),'p>.99',(Z.p_l>.99).sum())
pd.set_option('display.width',220); c='fam exp m q n_l days_l won_l refused_l blind_l p_l n_e refused_e blind_e p_e'.split()
print(P[P.fam==0][c].round(3).to_string(index=False)); print('p<.03'); print(Z[Z.p_l<.03][c].round(3).to_string(index=False)); print('dear better, p>.97'); print(Z[Z.p_l>.97][c].round(3).to_string(index=False))
