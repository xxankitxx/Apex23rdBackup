import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd
W='D:/ApexOptions/research/loss30/agents/12_work/'; F=L.facts(); q=F[F.period=='last30'].drop_duplicates(['day','rr','strike','t_in']); cv,cs=q.vs_avg10.quantile(.8),q.spread_pct.quantile(.8); print('cuts',cv,cs); odd=set(L.L30[::2]); rng=np.random.default_rng(4)
F['mine']=F.book.str[:3].isin(['n01','n02','n06']); n=F.dte>0; R={'avg10':n&(F.vs_avg10>=cv),'spread':n&(F.spread_pct>=cs)}; R['either']=R['avg10']|R['spread']
def gap(U,m):
    g=pd.DataFrame(dict(d=U.day,a=U.cost.where(m),an=m*1.,b=U.cost.where(~m),bn=(~m)*1.)).groupby('d').sum().values; r=rng.integers(0,len(g),(2000,len(g))); q=g[r].sum(1); return '(%.2f,%.2f)'%tuple(np.nanpercentile(q[:,0]/q[:,1]-q[:,2]/q[:,3],[5,95]))
for k,m in R.items():
    F['r_'+k]=m
    for nm,U in(('my books',F[F.mine&(F.book!='n01_ctl_price_ind')]),('other books',F[~F.mine].drop_duplicates('trade')),('random_entry',F[F.book=='random_entry']),('apex_edge',F[F.book=='apex_edge']),('spot_orb45',F[F.book=='spot_orb45'])):
        for p in('last30','early16'):
            x=U[(U.period==p)&(U.dte>0)]; a=x['r_'+k]; o=x.day.isin(odd)
            if a.sum()<1: continue
            f=lambda z:round(x.cost[z&a].mean()-x.cost[z&~a].mean(),2); print(k,nm,p,'refused',int(a.sum()),'days',x.day[a].nunique(),'avg',round(x.cost[a].mean(),2),'rest',round(x.cost[~a].mean(),2),gap(x,a),'winners refused',int((x.cost[a]>0).sum()),'losers',int((x.cost[a]<=0).sum()),'odd',f(o) if p=='last30' else '','even',f(~o) if p=='last30' else '')
rows=[]
for k in R:
    f=set(zip(F.book[F['r_'+k]],F.day[F['r_'+k]],F.t_in[F['r_'+k]])); pick=lambda r,h:(r['book'],r['day'],r['t_in']) not in f
    for ds,nm in((L.L30,'L30'),(L.E16,'E16')):
        P=['apex_edge','spot_orb45']; A,B=L.acct(P,ds),L.acct(P,ds,pick); print('account',k,nm,L.show(A)['avg_day'],L.show(B)['avg_day'],len(A['trades']),len(B['trades'])); rows+=[('9 stretched',k,'account '+'>'.join(P),d,round(A['days'][d],2),round(B['days'][d],2),len([t for t in A['trades'] if t['day']==d])-len([t for t in B['trades'] if t['day']==d])) for d in ds]
    g=lambda c:((1+c/100).prod()-1)*100
    for (b,d),x in F.groupby(['book','day']): y=x[~x['r_'+k]]; rows.append(('9 stretched',k,b,d,round(g(x.cost),2),round(g(y.cost),2),len(x)-len(y)))
r=pd.read_csv(W+'rules.csv'); r=r[r.idea!='9 stretched']; pd.concat([r,pd.DataFrame(rows,columns=r.columns)]).to_csv(W+'rules.csv',index=False)
