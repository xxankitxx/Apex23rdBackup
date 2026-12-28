import pickle,numpy as np,pandas as pd
L,LR,TH=pickle.load(open('two8.pkl','rb')); C=['day','exp','m','cost','added']; r=np.random.default_rng(1)
def day(x,ix): return x.sort_values('m',kind='stable').groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100).reindex(ix).fillna(0)
def cmp(a,b):
    ix=sorted(set(a.day)|set(b.day)); z=(day(b,ix)-day(a,ix)).values; m=[z[r.integers(0,len(z),len(z))].mean() for _ in range(2000)]
    return 'days %d day gain %+.2f (%+.2f to %+.2f) odd %+.2f even %+.2f 1st yr %+.2f 2nd %+.2f'%(len(ix),z.mean(),*np.percentile(m,[5,95]),z[::2].mean(),z[1::2].mean(),z[:len(z)//2].mean(),z[len(z)//2:].mean())
for nm,S in(('LEADER',L),('RANDOM',LR)):
    A=pd.DataFrame(S[None],columns=C)
    for e in(True,False):
        a=A[A.exp==e]; print('\n',nm,'expiry' if e else 'other','plain: trades',len(a),'lost',(a.cost<=0).sum(),'avg %+.2f'%a.cost.mean())
        for R in list(S)[1:]:
            b=pd.DataFrame(S[R],columns=C); b=b[b.exp==e]
            if len(a)==len(b) and abs(a.cost.values-b.cost.values).max()<.01: continue
            ad=b[b.added==1]; print('  ',R,cmp(a,b),'| trades',len(b),'lost',(b.cost<=0).sum(),'avg %+.2f'%b.cost.mean(),'| added',len(ad),'avg %+.2f'%ad.cost.mean() if len(ad) else '')
print(); A=pd.DataFrame(TH['own10'],columns=C)
for k,v in TH.items(): b=pd.DataFrame(v,columns=C); print(k,'trades',len(b),'days',b.day.nunique(),'lost',(b.cost<=0).sum(),'avg %+.2f'%b.cost.mean(),cmp(A,b) if k!='own10' else '')
