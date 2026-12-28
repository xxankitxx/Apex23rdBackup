import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd,calendar,time
W='D:/ApexOptions/research/loss30/agents/12_work/'; W0='D:/ApexOptions/research/shadow30/agents/12_work/data/'
F=L.facts(); mine=[b for b in F.book.unique() if b[:3] in('n01','n02','n06')]; F=F[~F.book.isin(mine)&F.dte.notna()].copy()
F['i']=[int(t-calendar.timegm(time.strptime(d,'%Y-%m-%d'))+19800-33300) for t,d in zip(F.t_in,F.day)]; F['s']=np.where(F.rr=='CE',1,-1)
G=dict(bl=['ctl_breadth','n06_lead'],flow=['ctl_flow','n01_rel'],turn=['ctl_mr','ctl_price_ind','n02_relax','n01_rev'])
for n in G: F['a_'+n]=False; F['w_'+n]=False
for d,g in F.groupby('day'):
    S=pd.read_csv(W0+f'sig_{d}.csv')
    for n,v in G.items():
        for s in(1,-1):
            z=np.sort(S.i[S.name.isin(v)&(S.dir==s)].values)+1
            h=np.searchsorted(z,g.i.values,'right')-np.searchsorted(z,g.i.values-30,'left')>0
            F.loc[g.index[h&(g.s.values==-s)],'a_'+n]=True; F.loc[g.index[h&(g.s.values==s)],'w_'+n]=True
F.to_pickle(W+'k.pkl')
rng=np.random.default_rng(3)
def bm(x):
    g=x.groupby('day').cost.agg(['sum','size']).values
    if len(g)<4: return ''
    r=rng.integers(0,len(g),(1500,len(g))); m=g[r].sum(1); q=m[:,0]/m[:,1]; return '(%.2f,%.2f)'%tuple(np.percentile(q,[5,95]))
odd=set(L.L30[::2])
for p in('last30','early16'):
    U=F[(F.period==p)&(F.book!='random_entry')].drop_duplicates('trade')
    print(p,'distinct',len(U),round(U.cost.mean(),2))
    for n in G:
        for k in('a_','w_'):
            x=U[U[k+n]]; o=x[x.day.isin(odd)]; e=x[~x.day.isin(odd)]; print(' ',k+n,len(x),x.day.nunique(),'avg',round(x.cost.mean(),2),bm(x),'won',round((x.cost>0).mean(),2),'rest',round(U[~U[k+n]].cost.mean(),2),'odd',round(o.cost.mean(),2),'even',round(e.cost.mean(),2))
for b in('apex_edge','spot_orb45','spot_pb45','c20_9y','RAW','spot_dc12_t12','noise_brk','random_entry'):
    for p in('last30','early16'):
        x=F[(F.book==b)&(F.period==p)]; print(b,p,len(x),round(x.cost.mean(),2),{k+n:(int(x[k+n].sum()),round(x[x[k+n]].cost.mean(),2)) for n in G for k in('a_','w_')})
rows=[]
for n in G:
    f=set(zip(F.book[F['a_'+n]],F.day[F['a_'+n]],F.t_in[F['a_'+n]])); pick=lambda r,h:(r['book'],r['day'],r['t_in']) not in f
    for P in(['apex_edge'],['apex_edge','spot_orb45']):
        for nm,ds in(('L30',L.L30),('E16',L.E16)):
            A,B=L.acct(P,ds),L.acct(P,ds,pick); print(n,P,nm,L.show(A)['avg_day'],L.show(B)['avg_day'],len(A['trades']),len(B['trades']))
            ca=pd.Series([t['day'] for t in A['trades']]).value_counts(); cb=pd.Series([t['day'] for t in B['trades']]).value_counts()
            rows+=[('7 clock',n,'account '+'>'.join(P),d,round(A['days'][d],2),round(B['days'][d],2),int(ca.get(d,0)-cb.get(d,0))) for d in ds]
    for b,g in F.groupby('book'):
        for d,x in g.sort_values('t_in').groupby('day'):
            y=x[~x['a_'+n]]; f=lambda c:((1+c/100).prod()-1)*100; rows.append(('7 clock',n,b,d,round(f(x.cost),2),round(f(y.cost),2),len(x)-len(y)))
r=pd.read_csv(W+'rules.csv'); r=r[r.idea!='7 clock']; pd.concat([r,pd.DataFrame(rows,columns=r.columns)]).to_csv(W+'rules.csv',index=False)
