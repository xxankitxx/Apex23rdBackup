"""How many starts have a usable minute before them; no outcomes."""
from lib import *
import collections
s=pd.read_csv(H+'starts.csv'); C=collections.Counter(); rows=[]
for day,g in s.groupby('day'):
    keys,a,age,base=load(day); ix={k:i for i,k in enumerate(keys)}
    for r in g.itertuples():
        i=ix.get(r.key)
        if i is None: rows.append((day,r.key,r.t_in,-1,0,0,np.nan,np.nan)); continue
        sec=int(np.floor(r.t_in))-base
        A=a[i]; ok=usable(A,age[i])
        lo=max(0,sec-60); w=np.flatnonzero(ok[lo:sec])+lo     # the 60 whole seconds before the purchase second
        if len(w)==0: rows.append((day,r.key,r.t_in,sec,0,999,np.nan,np.nan)); continue
        j=w[-1]; mid=(A[j,1]+A[j,3])/2
        rows.append((day,r.key,r.t_in,sec,len(w),sec-j,mid,mid/r.px-1))
q=pd.DataFrame(rows,columns='day key t_in sec n60 lag mid disc'.split()); q.to_csv(H+'quality.csv',index=False)
print('starts',len(q),'no contract',int((q.sec==-1).sum()),'no quote in 60 s',int((q.n60==0).sum()))
print('n60 quantiles',q.n60.quantile([0,.005,.01,.02,.05,.1,.5]).to_dict())
print('lag',q.lag.value_counts().sort_index().head(8).to_dict(),'>5',int((q.lag>5).sum()))
print('disc>3%',int((q.disc.abs()>.03).sum()),'nan',int(q.disc.isna().sum()))
for n in (1,5,6,10,12,15,20,30):
    for L in (1,2,3,5,10,60):
        k=(q.n60>=n)&(q.lag<=L)&(q.disc.abs()<=.03); print(n,L,int(k.sum()),end=' | ')
    print()
