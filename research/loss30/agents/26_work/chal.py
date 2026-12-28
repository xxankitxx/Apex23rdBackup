from lib import *; import pickle; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
S={}; F=lambda q:tuple(round(float(x),2) for x in q)
for f in ('SAME_WIDE_LR','WIN_WIDE_LR','SIZE_WIDE_LR','STRAIGHT_WIDE_LR','SIZE_BOOK_LR','SAME_WIDE_GB','WIN_WIDE_GB','SIZE_WIDE_GB','SAME_NARROW_LR','SAME_LEAVEOUT_LR'): S[f]=pickle.load(open(f's_{f}.pkl','rb'))
def cuts(s,p):
    c=np.full(len(DAYS),np.inf)
    for d in np.unique(di[np.isfinite(s)]):
        k=(di<d)&np.isfinite(s)&~re
        if k.any(): c[d]=np.percentile(s[k],p)
    return c
same=M.same.values
for f in ('SAME_WIDE_LR','SAME_NARROW_LR','SAME_LEAVEOUT_LR','SAME_WIDE_GB'):
    s=S[f][0]
    for p in (95,96,97,98,99):
        c=cuts(s,p); ds=[d for d in np.unique(di[np.isfinite(s)]) if np.isfinite(c[d])]; D,T=account(s,c,ds); b=L.acct(['apex_edge','orb_right'],[DAYS[d] for d in ds])['days']; a=L.acct(['apex_edge'],[DAYS[d] for d in ds])['days']
        print(f,p,line(D,T),'same-exit avg',round(np.nanmean(same[T]),2),'pair day',round(b.mean(),2),'gain',F(rng(D.values-b.values)),'Pullback day',round(a.mean(),2))
    if f=='SAME_WIDE_LR':
        c=cuts(s,98); D,T=account(s,c,ds); print('  days',D.round(1).to_dict()); v=np.sort(cost[T])[::-1]; print('  without best 2 / 5 trades',v[2:].mean().round(2),v[5:].mean().round(2),'by book',M.book.values[T].tolist().__len__(),pd.Series(M.book.values[T]).value_counts().head(6).to_dict())
ds=[d for d in range(S_WIDE+3,len(DAYS))]; r=np.random.default_rng(9); names=[f for f in S if 'NARROW' not in f and 'LEAVE' not in f]
def allacc(perm=None):
    o=[]
    for f in names:
        s,q=S[f]; z=s if perm is None else s[perm]
        for h,p in ((0,50),(1,80),(2,90),(None,98)):
            c=q[:,h] if h is not None else cc[f]; D,T=account(z,c,ds); o.append((D.mean(),cost[T].mean() if len(T)>30 else -9))
    return np.array(o)
cc={f:cuts(S[f][0],98) for f in names}; A=allacc(); print('found: best day',A[:,0].max().round(2),'best trade',A[:,1].max().round(2),'middle of',len(A),'settings',np.median(A,0).round(2)); B=[]; a0=time.time()
while time.time()-a0<150 and len(B)<150:
    p=np.arange(len(M))
    for d in ds: i=np.flatnonzero((di==d)&~re); p[i]=r.permutation(i)
    x=allacc(p); B.append((x[:,0].max(),x[:,1].max(),*np.median(x,0)))
B=np.array(B); print(len(B),'shuffles: best day',np.percentile(B[:,0],[50,95]).round(2),'as good',(B[:,0]>=A[:,0].max()).mean().round(3),'| best trade',np.percentile(B[:,1],[50,95]).round(2),'as good',(B[:,1]>=A[:,1].max()).mean().round(3),'| middle setting trade',np.median(B[:,3]).round(2),'as good',(B[:,3]>=np.median(A,0)[1]).mean().round(3))
