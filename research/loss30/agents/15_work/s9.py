from lib import *
A=pd.read_pickle('A.pkl'); A=A[A.day>='2026-11-12']; A['sale']=A.ask*(1+(A.cost+.3)/100); R=[]
for (a,d),g in A.sort_values('t_in').groupby(['book','day']):
    last={}
    for r in g.itertuples():
        q=last.get(r.key)
        if q is not None and r.t_in-q[0]<=900: R.append((a,d,r.trade,r.src,r.ask/q[1]-1,q[2]>0,r.cost,r.t_in,r.key))
        last[r.key]=(r.t_out,r.sale,r.cost)
R=pd.DataFrame(R,columns='acct day trade src dearer lastwon cost t key'.split()); X=R.drop_duplicates('trade'); f=lambda t:pd.to_datetime(t+19800,unit='s').strftime('%H:%M:%S')
print('distinct re-buys within 15 min',len(X)); print(X.groupby([X.dearer>0,'lastwon']).cost.agg(['size',lambda v:(v<=0).sum(),'mean']).round(2)); print(X[X.dearer>0].groupby(X.src.str[:6]).cost.agg(['size',lambda v:(v<=0).sum(),'mean']).round(2))
m=R[(R.acct=='conductor_m')&(R.dearer>0)]; print(m.groupby('day').cost.agg(['size',lambda v:(v<=0).sum(),'sum']).round(1).T.to_string()); print(m[m.cost>10].assign(tm=m.t.map(f))[['day','tm','src','key','dearer','cost']].to_string())
r=pd.read_csv('rules.csv'); print(len(r),r.groupby(['idea','setting']).book.nunique().to_string())
ds=[d for d in L.L30 if d>='2026-11-17']; st=starts(); O=[]
for a,g in A.groupby('book'):
    g=g[g.day.isin(ds)]
    if st[a]<='2026-11-17' and len(g)>9: O.append((a,round(len(g)/27,1),round(g.src.isin(['apex_edge','spot_orb45']).mean()*100),round(g.src.str.startswith(('c20','ts_c20','st15')).mean()*100),round(g.src.str.startswith(('c20','ts_c20','st15')).values@g.cost.values),round(g.hold_min.median(),1),money(g,ds).mean().round(1)))
O=pd.DataFrame(O,columns='acct perday pair_share leader_share leader_sum hold day'.split()).sort_values('day',ascending=False); print(O.to_string(index=False)); print('corr trades/day vs result',O.perday.corr(O.day,method='spearman').round(2),'pair share',O.pair_share.corr(O.day,method='spearman').round(2))
w=A[A.src.isin(['ts_c20_9y','c20_9y','st15_c20_9y'])&(A.day=='2026-11-17')&A.book.isin(['conductor_candidate','conductor_m','conductor_v1'])].sort_values(['book','t_in']); print(w.assign(tm=w.t_in.map(f),out=w.t_out.map(f))[['book','tm','out','src','rr','strike','cost']].to_string())
