import hdr, numpy as np, pandas as pd
D=pd.read_pickle('D.pkl.gz'); s=D.st=='seen'
e=D[s&(((D['align'].abs()-1).abs()<1e-4)|((D.share-.8).abs()<1e-5)|((D.first_s-5).abs()<1e-5))]
print(e[['day','book','time_in','key','paid_per_unit','align','share','first_s','ok']].to_string())
ok=s&(D.gap!='True')&(D['align'].abs().round(5)<=1)&(D.share.round(5)>=.8)&(D.gapmax<=10)&(D.first_s.round(5)<=5); print('screened with the document\'s 5-decimal rounding',int(ok.sum()),'against',int(D.ok.sum())); D['ok']=ok; D.to_pickle('D.pkl.gz',compression={'method':'gzip','compresslevel':1})
D['end2']=D.t_out.fillna(D.hold_s); U=D[~D[['day','key','t_in','end2','paid_per_unit','sold_per_unit','qty','basis']].duplicated()]; print('distinct tuples',len(U),'screened',int(U.ok.sum()),'lost',int((U.ok&(U.res<0)).sum()))
L=sorted(D.day.unique())[-30:]; x=D[D.day.isin(L)]; y=x[~x[['day','key','t_in','end2','paid_per_unit','sold_per_unit','qty','basis']].duplicated()]; z=x[~x[['day','key','t_in','end2']].duplicated()]
print('last 30 sessions: rows',len(x),'their tuples',len(y),'same purchase and sale once',len(z),'| docs/192-193 say 43,860 rows and 23,332 different'); 
k=y.groupby(['day','key','t_in','end2']).agg(n=('qty','size'),q=('qty','nunique'),b=('basis','nunique')); m=k[k.n>1]; print('repeats inside their tuples: purchases counted more than once',len(m),'extra copies',int((m.n-1).sum()),'because units differ',int((m.q>1).sum()),'because the price basis differs',int((m.b>1).sum()),'most copies of one trade',int(k.n.max()))
k=U.groupby(['day','key','t_in','end2']).size(); print('46 sessions: extra copies',int((k-1).sum()),'most copies of one purchase',int(k.max()),k.idxmax())
w=D.groupby(['day','key','t_in','end2']).book.nunique(); print('one purchase-and-sale appears in how many books: middle',w.median(),'mean',round(w.mean(),2),'most',int(w.max()),'| share of rows that are copies',round(1-len(w)/len(D),3))
