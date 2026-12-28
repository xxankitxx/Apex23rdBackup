"""The partial total on the pair: chance, halves, by book, without the best trades."""
import io,contextlib
src=open('D:/ApexOptions/research/live23dec/L/extra.py',encoding='utf-8').read().split("for g,nm in((pair")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
g=sorted([t for t in pair if t['r'].get('partial total') is not None],key=lambda t:t['t_in'])
x=np.array([t['r']['partial total'] for t in g]);r=np.array([t['ret'] for t in g]);d=np.array([t['day'] for t in g]);bk=np.array([t['book'] for t in g])
us=sorted(set(d));di=np.array([us.index(q) for q in d]);w=(r>0)*100.
def go(m,l,B=20000):
    q1,q2=np.quantile(x[m],[1/3,2/3]);lab=np.where(x[m]<=q1,0,np.where(x[m]>q2,2,1));o=np.ones(m.sum())
    bs=np.array([stat(lab,w[m],r[m],np.bincount(rng.integers(0,len(us),len(us)),minlength=len(us))[di[m]].astype(float)) for _ in range(B)])
    print(l,m.sum(),'cuts %.0f %.0f'%(q1,q2),[('%d: %.0f%% %+.1f'%((lab==k).sum(),w[m][lab==k].mean(),r[m][lab==k].mean())) for k in(0,1,2)],'diff',np.round(stat(lab,w[m],r[m],o),1),'p',[round(float(2*min(np.nanmean(bs[:,j]<=0),np.nanmean(bs[:,j]>=0))),4) for j in(0,1)])
go(np.ones(len(x),bool),'all')
for a,b,l in((0,len(us)//2,'first half'),(len(us)//2,99,'second half')): go((di>=a)&(di<b),l,2000)
for b in PAIR: go(bk==b,b,2000)
k=np.ones(len(x),bool);k[np.argsort(-r)[:1]]=False;go(k,'without best trade',2000);k[np.argsort(-r)[:3]]=False;go(k,'without best 3',2000)
for drop in M:
    N={n:f for n,f in M.items() if n!=drop}
    y=np.array([100*np.mean([f(t['r'][n]) for n,f in N.items() if t['r'].get(n) is not None]) for t in g]);q1,q2=np.quantile(y,[1/3,2/3]);print('leaving out',drop,np.round((w[y>q2].mean()-w[y<=q1].mean(),r[y>q2].mean()-r[y<=q1].mean()),1))
