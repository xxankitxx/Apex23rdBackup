import pandas as pd,numpy as np,sys
sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,bench as B
a=pd.read_pickle('own30.pkl')
for b in('straddle_spike','futures_only','premium_momentum','fade_switch','random_entry','fade60','fade60x','fade3x'):
    x=a[a.book==b]; print(b,x.regime.value_counts().to_dict()); print('  ',x.why.iloc[:2].tolist(), x.ep_type.value_counts().to_dict())
f=a[a.book=='fade_switch']; print(f.groupby('ep_type').agg(n=('cost','size'),g=('gross','mean'),c=('cost','mean'),nif=('nif','mean')))
e=pd.read_pickle('ownE.pkl'); f=e[e.book=='fade_switch']; print(f.groupby('ep_type').agg(n=('cost','size'),g=('gross','mean'),c=('cost','mean'),nif=('nif','mean')))
# contracts per expiry day around atm
for d in ('2026-11-17','2026-12-15','2026-12-22','2026-12-10','2026-11-12','2026-10-27'):
    D=B.day(d); ex=sorted({k.split('|')[2] for k in D.keys if 'OPT' in k}); print(d,len(D.keys),ex,np.nanmin(D.spot),np.nanmax(D.spot))
    for e_ in ex[:1]:
        print({r:sorted(int(k.split('|')[3]) for k in D.keys if 'OPT' in k and k.split('|')[2]==e_ and k.endswith(r)) for r in('CE','PE')})
