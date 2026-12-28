# what each up-and-lost trade did, book by book; fair share from the book's own win and loss sizes
import glob,pickle; from c import *
O=[x for f in glob.glob(W+'f[0-3].pkl') for x in pickle.load(open(f,'rb'))]; T=pd.DataFrame([{k:v for k,v in x.items() if k not in('fire','snap','nx')} for x in O]); T['l']=T.cost<=0; T['rest']=T.cost-T.v0; T['per']=np.where(T.day.isin(L.L30),'last30','early16')
R=T[T.src=='real']; rng=np.random.default_rng(2)
print('distinct trades 5 % up',len(R),'lost',R.l.sum(),'rest after first +5:',R.rest.mean().round(3))
def boot(x,c='rest'):
    g=x.groupby('day')[c].agg(['sum','size']); v=g.values; i=rng.integers(0,len(v),(2000,len(v))); q=v[i].sum(1); q=q[:,0]/q[:,1]; return np.percentile(q,5),np.percentile(q,95)
for s,x in T.groupby(['per','src']): print(s,len(x),'lost %.0f%%'%(100*x.l.mean()),'rest %+.2f (%.2f to %.2f)'%(x.rest.mean(),*boot(x)))
B=R[R.per=='last30'].assign(book=lambda d:d.books.str.split('|')).explode('book'); out=[]
for b,x in B.groupby('book'):
    if len(x)<12: continue
    w,l=x[~x.l],x[x.l]; Wm,Lm=w.cost.mean(),l.cost.mean() if len(l) else np.nan; fair=100*(Wm-x.v0.mean())/(Wm-Lm) if len(l) else np.nan; lo,hi=boot(x)
    out.append(dict(book=b,up5=len(x),days=x.day.nunique(),lost=len(l),lost_pct=100*len(l)/len(x),fair_pct=fair,rest=x.rest.mean(),lo=lo,hi=hi,avg_win=Wm,avg_loss=Lm,never10=(l.peak<10).mean()*100 if len(l) else np.nan,nifty_not_against=(l.nif_end>=0).mean()*100 if len(l) else np.nan,min_top_to_sale=((l.z-l.top)/60).median() if len(l) else np.nan))
C=pd.DataFrame(out).round(1).sort_values('rest'); C.to_csv(W+'upbooks.csv',index=False); pd.set_option('display.width',250,'display.max_rows',300,'display.max_columns',40); print(C.to_string(index=False))
l=R[R.l]; print('losers after +5: Nifty not against at sale',(l.nif_end>=0).mean(),'minutes top->sale',((l.z-l.top)/60).describe().round(1).to_dict(),'Nifty best',l.nif_top.describe().round(1).to_dict())
print(l.assign(pk=pd.cut(l.peak,[0,6,8,10,15,20,99])).groupby('pk').cost.agg(['size','mean','sum']).round(1)); print(R.assign(pk=pd.cut(R.peak,[0,6,8,10,15,20,999])).groupby('pk').l.agg(['size','mean']).round(2))
print('loser, Nifty at or above buy level:',l[l.nif_end>=0].groupby('dte0')[['cost','iv_end','nif_end']].mean().round(2),l[l.nif_end>=0].groupby('dte0').size())
