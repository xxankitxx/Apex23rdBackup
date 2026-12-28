import pandas as pd,numpy as np,json,glob,sys
W='D:/ApexOptions/research/ui30/doc194/13_work/'; A=['A3','A5','A8']; Bs=['B30','B60','B120','BN','B60b']; Cs=['C5','C8','C10','PF']; T=[]
def rng(x,n=4000):
    g=x.groupby('day').z.agg(['sum','size']).values; r=np.random.default_rng(3); i=r.integers(0,len(g),(n,len(g))); m=g[i,0].sum(1)/g[i,1].sum(1); return np.percentile(m,.5),np.percentile(m,99.5)
def line(v,c,rule,lab):
    v=v.copy(); new=v[c].astype(float); 
    if c[0] in 'AB' : new=new.fillna(0); miss=v[c].isna()
    else: miss=pd.Series(False,v.index)
    v['z']=new-v.base; ds=sorted(v.day.unique()); o=v.day.isin(ds[::2]); h=v.day.isin(ds[:len(ds)//2]); w=v.base>0; ch=v['f'+c] if ('f'+c) in v else new!=v.base; ch=ch.astype(bool)
    r=dict(set=lab,rule=c,n=len(v),days=len(ds),lost0=int((~w).sum()),lost1=int((new[~miss]<=0).sum()),bought=int((~miss).sum()),changed=int(ch.sum()),win_missed=int((miss&w).sum()),los_avoided=int((miss&~w).sum()),
        win_to_loss=int((~miss&w&(new<=0)).sum()),los_to_win=int((~miss&~w&(new>0)).sum()),base=v.base.mean(),new=new.mean(),gain=v.z.mean(),odd=v.z[o].mean(),even=v.z[~o].mean(),h1=v.z[h].mean(),h2=v.z[~h].mean(),dearer=v['dp'+c[1:]].median() if 'dp'+c[1:] in v else np.nan)
    r['lo'],r['hi']=rng(v); b=v.groupby('day').z.sum(); r['nobest']=(b.sum()-b.max())/len(v); T.append(r)
def go(x,cols,nm):
    for k in x.kind.unique():
        v=x[x.kind==k]
        for c in cols: line(v,c,c,nm+' '+k)
L=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(W+'live_*.pkl'))]); D=sorted(L.day.unique()); E=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(W+'ho_*.pkl'))]) if glob.glob(W+'ho_*.pkl') else None
import os; d30=[f[-14:-4] for f in sorted(glob.glob('D:/ApexOptions/research/books25dec/px/*.npz'))][-30:]
for b,cols in(('pb',A+Cs),('orb',Bs+Cs)):
    x=L[L.book==b]; go(x,cols,b+' live46'); go(x[x.day.isin(d30)],cols,b+' last30'); go(x[~x.day.isin(d30)],cols,b+' early16')
if E is not None: go(E,Bs+Cs,'orb 2y')
if os.path.exists(W+'hp.jsonl'): go(pd.DataFrame([r for l in open(W+'hp.jsonl') for r in json.loads(l)['L']]),A+Cs,'pb 2y')
t=pd.DataFrame(T).round(2); t.to_csv(W+'rules.csv',index=False); pd.set_option('display.width',260,'display.max_columns',40,'display.max_rows',400); print(t.to_string(index=False))
z=L[(L.book=='pb')&(L.kind=='real')]; print('turned >=3 at signal',(z.turned>=3).sum(),'of',z.turned.notna().sum(),'opp missing',(~z.opp.astype(bool)).sum())
