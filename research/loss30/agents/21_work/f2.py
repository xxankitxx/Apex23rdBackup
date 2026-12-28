from lib21 import *
import pickle
Y,Z=pickle.load(open(W+'fill.pkl','rb')); L3=set(L.L30); pd.set_option('display.width',300); r=np.random.default_rng(1)
t=[]
for (b,f),y in Y.groupby(['book','form']):
    y=y.set_index('day'); z=(y.new-y.old); a=z[z.index.isin(L3)]; e=z[~z.index.isin(L3)]; k=Z[(Z.book==b)&(Z.kind==f+' added')]; k3=k[k.day.isin(L3)]; ke=k[~k.day.isin(L3)]; bl=Z[(Z.book==b)&(Z.kind=='plain blocked')&Z.day.isin(L3)]; nn=y.new[y.index.isin(L3)]
    v=a.values; q=[v[r.integers(0,30,30)].mean() for _ in range(2000)]
    t.append(dict(form=f,book=b,added=len(k3),add_lost=int((k3.cost<=0).sum()),add_days=k3.day.nunique(),add_avg=k3.cost.mean(),blocked=len(bl) if f=='plain' else 0,blocked_avg=bl.cost.mean() if f=='plain' else np.nan,losing=int((nn<=0).sum()),gain=v.mean(),lo=np.percentile(q,5),hi=np.percentile(q,95),odd=v[::2].mean(),even=v[1::2].mean(),nobest=(v.sum()-v.max())/29,early=e.mean(),early_n=len(ke),early_avg=ke.cost.mean()))
t=pd.DataFrame(t).round(2)
for f in ('plain','hand','empty'):
    x=t[t.form==f].sort_values('gain',ascending=False); u=x[x.book!='random_entry']; print('\n',f,'| hurt',int((u.gain<0).sum()),'helped',int((u.gain>0).sum()),'of',len(u),'| losing days base 11, more',int((u.losing>11).sum()),'fewer',int((u.losing<11).sum())); print(x.drop(columns='form').to_string())
z=Z[Z.day.isin(L3)&(Z.book!='random_entry')]; print('\nALL books together (each book-trade once)'); print(z.groupby('kind').cost.agg(['size',lambda v:(v<=0).sum(),'mean','median']).round(2))
p=t[t.form=='plain'].set_index('book'); h=t[t.form=='hand'].set_index('book'); print('mean gain plain',round(p.gain.mean(),2),'hand',round(h.gain.mean(),2)); print('per-book gain vs added count corr',round(p.gain.corr(p.added,method='spearman'),2))
Y[Y.book!='random_entry'].assign(idea='F1 filler '+Y.form,setting=Y.form,old_day_pct=Y.old.round(3),new_day_pct=Y.new.round(3),changed_trades=Y.n)[['idea','setting','book','day','old_day_pct','new_day_pct','changed_trades']].to_csv(W+'r_fill.csv',index=False)
# F2 walk forward choice of the filler, hand-over form: best past added average, 15 trades on 8 days
A=Z[Z.kind=='hand added']; Yh=Y[Y.form=='hand'].set_index(['book','day']); out=[]; rn=np.zeros((2000,30)); log=[]
for j,d in enumerate(L.L30):
    q=A[A.day<d].groupby('book').agg(n=('cost','size'),k=('day','nunique'),m=('cost','mean')); q=q[(q.n>=15)&(q.k>=8)&(q.index!='random_entry')]; b=q.m.idxmax(); v=Yh.loc[(b,d)]; out.append((d,b,v.old,v.new,v.n)); c=np.array([Yh.loc[(x,d)].new for x in q.index]); rn[:,j]=c[r.integers(0,len(c),2000)]
o=pd.DataFrame(out,columns='day book old new n'.split()); m=rn.mean(1); print('\nF2 chosen filler:',o.book.value_counts().to_dict(),'day',round(o.new.mean(),2),'pair',round(o.old.mean(),2),'losing',int((o.new<=0).sum()),'added',int(o.n.sum()),'| random filler day',round(np.median(m),2),'luck',round((m>=o.new.mean()).mean(),3))
aa=A.merge(o[['day','book']],on=['day','book']); print('added trades of chosen',len(aa),'lost',int((aa.cost<=0).sum()),'avg',round(aa.cost.mean(),2))
o.assign(idea='F2 chosen filler',setting='hand',old_day_pct=o.old,new_day_pct=o.new,changed_trades=o.n)[['idea','setting','book','day','old_day_pct','new_day_pct','changed_trades']].round(3).to_csv(W+'r_f2.csv',index=False)
e=Y[(Y.form=='empty')&Y.day.isin(L3)]; print('days with no pair trade before 11:00 (days where any filler could act)',e[e.n>0].day.nunique(),sorted(e[e.n>0].day.unique()))
