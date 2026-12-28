from common import *
F=pd.read_pickle(W+'F30.pkl'); fs=sorted(F.fam.unique()); g={f:F[F.fam==f] for f in fs}
base=F.t_in.min(); F['z']=F.day.map({d:n for n,d in enumerate(sorted(F.day.unique()))})*2e5+(F.rr=='CE')*1e5+(F.t_in-F.day.map(F.groupby('day').t_in.min())); g={f:np.sort(F.z[F.fam==f].values) for f in fs}
def ov(a,b,sh=0,w=5): return ((np.searchsorted(b+sh,a+w,'right')>np.searchsorted(b+sh,a-w,'left')).mean())
r=[]
for p in fs:
    for q in fs:
        if p!=q: r.append((round(ov(g[p],g[q]),2),round((ov(g[p],g[q],600)+ov(g[p],g[q],-600))/2,2),p,q,len(g[p])))
print('share of p entries with q buying same side within 5 s; same after moving q by 10 min'); [print(x) for x in sorted(r,reverse=True)[:22]]
print(F.groupby('fam').size().to_string())
