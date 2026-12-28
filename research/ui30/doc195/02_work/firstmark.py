import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; S=pd.read_pickle(W+'acct2.pkl'); R=pd.read_pickle(W+'R.pkl'); rng=np.random.default_rng(195)
R['book']=S.book; R['tf']=S.tf; R['time_in']=S.time_in; R['key']=S.key; R['old']=S.trade_age_in.astype(float)>3600
def boot(v,day,f=np.mean,n=5000):
    d=pd.Series(v).groupby(np.asarray(day)).apply(lambda x:x.values); k=len(d); d=list(d); o=[f(np.concatenate([d[q] for q in rng.integers(0,k,k)])) for _ in range(n)]; return np.quantile(o,[.025,.975])
print('B. FIRST MARK. mark0 = the bid the engine wrote at the purchase; marki = last bid of that second; first = the document')
for nm,Q in (('all 334',R),('without the frozen 19 Oct price',R[~R.old]),('document 282',R[~R.bad])):
    w,l=Q[Q.out>0],Q[Q.out<0]
    print(f'\n{nm}: document first mark comes {Q["first_t"].median():.2f} s after the purchase (median), 90 % within {Q["first_t"].quantile(.9):.2f} s, latest {Q["first_t"].max():.1f} s')
    for c in ('mark0','marki','first'):
        print(f'  {c:6} red: winners {int((w[c]<0).sum())}/{int(w[c].notna().sum())} = {100*(w[c]<0).sum()/w[c].notna().sum():.1f} %, losers {int((l[c]<0).sum())}/{int(l[c].notna().sum())} = {100*(l[c]<0).sum()/l[c].notna().sum():.1f} %; median {w[c].median():+.2f} / {l[c].median():+.2f}; mean {w[c].mean():+.2f} / {l[c].mean():+.2f}')
Q=R[~R.old]; d=(Q['first']-Q.mark0); print('\nfirst minus mark0, % of paid: mean',round(d.mean(),3),'median',round(d.median(),3),'95 % by days',np.round(boot(d.values,Q.day),3),' better',int((d>0).sum()),'worse',int((d<0).sum()),'same',int((d==0).sum()))
for nm,q in (('winners',Q[Q.out>0]),('losers',Q[Q.out<0])): d=q['first']-q.mark0; print('  ',nm,'mean',round(d.mean(),3),'95 %',np.round(boot(d.values,q.day),3))
for nm,q in (('last-price basis (326)',Q[~Q.tf]),('true fills (8)',Q[Q.tf])): d=q['first']-q.mark0; print('  ',nm,len(q),'mark0 mean',round(q.mark0.mean(),2),'first mean',round(q['first'].mean(),2),'mean diff',round(d.mean(),3))
q=Q[Q.tf]; print(q[['day','time_in','key','paid','mark0','marki','first','first_t','out']].round(2).to_string())
print('\nD. WHO IS REMOVED. winners removed',int((R.bad&(R.out>0)).sum()),'of',int((R.out>0).sum()),'losers removed',int((R.bad&(R.out<0)).sum()),'of',int((R.out<0).sum()))
D=R[R.bad]; print(' removed winners sum',round(D.out[D.out>0].sum()),'removed losers sum',round(D.out[D.out<0].sum()),'net',round(D.out.sum()))
def diff(Q):
    a=Q[Q.bad]; b=Q[~Q.bad]; return 100*((a.out>0).mean()-(b.out>0).mean()),a.outpct.mean()-b.outpct.mean()
days=R.day.unique(); gb={d:g for d,g in R.groupby('day')}; o=[]
for _ in range(2000):
    q=pd.concat([gb[x] for x in rng.choice(days,len(days))]); 
    if q.bad.any(): o.append(diff(q))
o=np.array(o); print(' winner share removed minus kept',np.round(diff(R)[0],1),'points, 95 %',np.round(np.quantile(o[:,0],[.025,.975]),1),'; mean result % removed minus kept',np.round(diff(R)[1],2),'95 %',np.round(np.quantile(o[:,1],[.025,.975]),2))
F=S.f_price; near=S.near
for nm,m in (('price rose over 1 % inside the second',F&(near>0)),('price fell over 1 % inside the second',F&(near<0))): q=R[m]; print(' ',nm,len(q),'won',int((q.out>0).sum()),'sum',round(q.out.sum()),'first mark red',int((q['first']<0).sum()))
print('\nremoved by month:'); print(pd.crosstab(R.day.str[5:7],R.bad).to_string())
print('\nbiggest removed results:'); q=R[R.bad].copy(); q['flags']=[', '.join(c for c in ('f_price','f_share','f_gap','f_late','f_ledger') if S.loc[i,c]) for i in q.index]; q['repaired_out']=q.bad2; print(q.reindex(q.out.abs().sort_values(ascending=False).index)[['day','time_in','key','out','s60','flags','repaired_out']].head(12).round(0).to_string())
print('\nPOINT 2 by days:')
for nm,Q in (('all 334',R),('document 282',R[~R.bad]),('repaired 314',R[~R.bad2])):
    n=Q[Q.s60<0]; v=n.out-n.s60; ci=boot(v.values,n.day,np.sum); print(f'  {nm}: {len(n)} red, exits minus marks Rs {v.sum():,.0f}, 95 % by whole days {ci[0]:,.0f} to {ci[1]:,.0f}; three biggest {np.round(v.sort_values(ascending=False).head(3).values).tolist()}; median {v.median():,.0f}')
