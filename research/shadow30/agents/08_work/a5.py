import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, pandas as pd, numpy as np, pickle
T=Q.t30(); y=T[T.book=='c20_9y']; f=T[T.book=='fx_c20_9y']; n=pd.concat([f[f.dte!=0],y[y.dte==0]]).sort_values(['day','t_in'])
z=Q.judge(y,n); print({k:v for k,v in z.items() if k not in('old','new')}); print(z['old']); print(z['new'])
a,b=Q.daily(y),Q.daily(n); 
# changed trades on ordinary days
m=y[y.dte!=0].merge(f[f.dte!=0],on=['day','rr','strike'],how='outer',suffixes=('','_n')); same=((m.t_in-m.t_in_n).abs()<=3)&((m.t_out-m.t_out_n).abs()<=2); 
F=f[f.dte!=0]; own=F.groupby('day').size(); s=m[same].groupby('day').size(); chg=own.sub(s,fill_value=0)
rows=[('9 fx on ordinary days only','as built','c20_9y',d,round(a.get(d,0),3),round(b.get(d,0),3),int(chg.get(d,0))) for d in Q.L30]
print('changed',chg.sum(),'days',(chg>0).sum(), 'winners lost', int(((m.t_in-m.t_in_n).abs().le(3)&(m.cost>0)&(m.cost_n<=0)).sum()),'days diff',(b-a).round(1).to_dict())
R=pickle.load(open('rows0.pkl','rb'))+rows+pickle.load(open('rows_thr.pkl','rb'))+pickle.load(open('rows5.pkl','rb'))
D=pd.DataFrame(R,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')); D.to_csv('rules.csv',index=False); print(D.groupby(['idea','setting','book']).agg(n=('day','size'),chg=('changed_trades','sum'),days=('changed_trades',lambda v:(v>0).sum())).to_string())
D['z']=D.new_day_pct-D.old_day_pct; print(D.groupby(['idea','setting','book']).z.mean().round(2).to_string())
# ordinary-day pairs: fx against parent, by odd and even session
o=[d for i,d in enumerate(Q.L30) if i%2==0]
p=m[(m.t_in-m.t_in_n).abs()<=3]; p=p[(p.t_out-p.t_out_n).abs()>2]; print('pairs',len(p),'odd %.2f even %.2f'%((p.cost_n-p.cost)[p.day.isin(o)].mean(),(p.cost_n-p.cost)[~p.day.isin(o)].mean()))
q=F[~F.t_in.isin(p.t_in_n)&~F.t_in.isin(m[same].t_in_n)]; print('own extra trades on ordinary days',len(q),q.cost.mean(),(q.cost<=0).sum())
