from lib import *
F=L.facts(); T=pd.DataFrame([t for b in FAM for d in DAYS for t in L.legs(b,d)])[['book','day','a','z','rr','cost','how','dear']]
T['how']=T.how.fillna('ORB'); T=T.sort_values(['book','day','a']).reset_index(drop=True); g=T.groupby('book')
T['prev']=g.cost.shift(); T['prevhow']=g.how.shift(); T['n']=T.groupby(['book','day']).cumcount(); T['pday']=g.day.shift(); T['same']=T.pday==T.day
T['l2']=(T.prev<=0)&(g.cost.shift(2)<=0)
base=T.groupby('book').cost.transform('mean'); T['x']=T.cost-base      # against the book's own average
def line(n,q):
    dm=q.groupby('day').x.agg(['sum','size']); r=np.random.default_rng(1); k=len(dm)
    if k<2: print(n,'none'); return
    i=r.integers(0,k,(3000,k)); s=dm['sum'].values[i].sum(1)/dm['size'].values[i].sum(1)
    print(f"{n:52s} n {len(q):5d} lost {100*(q.cost<=0).mean():4.0f}% avg {q.cost.mean():+.2f} vs own avg {q.x.mean():+.2f} ({np.percentile(s,5):+.2f} to {np.percentile(s,95):+.2f}) days {k}")
for nm,B in (('ALL FAMILIES',FAM),('FOUR',FOUR),('PAIR',PAIR)):
    q=T[T.book.isin(B)]; print('==',nm)
    line('after a win',q[q.prev>0]); line('after a loss',q[q.prev<=0]); line('after a straight loss',q[q.prevhow=='STRAIGHT']); line('after another kind of loss',q[(q.prev<=0)&(q.prevhow!='STRAIGHT')]); line('after two losses',q[q.l2])
    s=q[q.same]; line('same day, after a win',s[s.prev>0]); line('same day, after a straight loss',s[s.prevhow=='STRAIGHT']); line('same day, after two losses',s[s.l2])
    line('first trade of the day',q[q.n==0]); line('second',q[q.n==1]); line('third or later',q[q.n>1])
# sides and company
by={d:x.sort_values('z') for d,x in T.groupby('day')}; O=[]
for d,x in by.items():
    a,z,s,c,b=x.a.values,x.z.values,(x.rr=='CE').values,x.cost.values,x.book.values
    for j in range(len(x)):
        dn=z<a[j]-1; me=s==s[j]; op=(a<a[j]-1)&(z>=a[j]-1)&(b!=b[j]); w=lambda m:(1+(c[m]>0).sum())/(2+m.sum()); r=dn&(z>=a[j]-3600)
        O.append((x.index[j],w(dn&me),w(dn&~me),w(r&me),w(r&~me),(dn&me).sum(),(op&me).sum(),(op&~me).sum()))
O=pd.DataFrame(O,columns='i wm wo rm ro nm hs ho'.split()).set_index('i'); T=T.join(O); T.to_pickle('T.pkl')
for nm,B in (('ALL FAMILIES',FAM),('FOUR',FOUR),('PAIR',PAIR)):
    q=T[T.book.isin(B)]; print('==',nm); line('this side has won less than the other today',q[q.wm<q.wo]); line('this side has won more',q[q.wm>q.wo]); line('last 60 min: less',q[q.rm<q.ro]); line('last 60 min: more',q[q.rm>q.ro])
    line('0-1 families hold this side now',q[q.hs<=1]); line('6+ hold this side now',q[q.hs>=6]); line('more hold the other side now',q[q.ho>q.hs])
R=mat(FAM); A=np.array([awake(FAM,i) for i in range(ND)]); 
from scipy.stats import spearmanr
def carry(R,A,back,ds):
    v=[]
    for i in ds:
        if i<back: continue
        k=A[i-back] & A[i]
        if k.sum()<6: continue
        v.append(spearmanr(R[i-back:i,k].mean(0),R[i,k])[0])
    return np.nanmean(v),len(v)
r=np.random.default_rng(0)
for back in(1,3,5,10,20):
    o,n=carry(R,A,back,range(ND)); s=[carry(R[p],A[p],back,range(ND))[0] for p in (r.permutation(ND) for _ in range(200))]
    print(f'rank of books over the last {back} days against today: {o:+.3f} on {n} days; days shuffled {np.mean(s):+.3f} ({np.percentile(s,5):+.3f} to {np.percentile(s,95):+.3f})')
print('hindsight: best single book of FAM over 46 days', sorted(((round(R[:,j].mean(),2),b) for j,b in enumerate(FAM)),reverse=True)[:6]); print('hindsight: each day best book', R.max(1).mean().round(1)); print('avg of all awake',np.mean([R[i,A[i]].mean() for i in range(ND)]).round(2))
