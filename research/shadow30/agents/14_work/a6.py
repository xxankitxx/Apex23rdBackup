from lib14 import *
s=pd.read_pickle('sig.pkl'); t=pd.read_pickle('t30.pkl'); rng=np.random.default_rng(3)
def dd(q):
    q=q.sort_values('t').drop_duplicates('i'); keep=[];last={}
    for r in q.itertuples(): k=(r.day,r.key); keep.append(not(k in last and r.t-last[k]<10)); last[k]=r.t
    return q[keep]
W=[('conductor','.','all refusals'),('conductor','same side','same side'),('conductor','summit','summit rules'),('conductor','quant veto','quant vetoes'),('conductor_candidate','R-021','R-021 siblings on expiry')]
W+=[(f'conductor_{f}','last #|last \\d+ (?:expiry|normal) sessions','bench '+f) for f in('candidate','f1','f3','f4','f5','f6')]+[('conductor_f1','R-028','own rule'),('conductor_f3','R-022','own rule'),('conductor_f4','R-030','own rule'),('conductor_f6','R-031','own rule')]
for a,k,n in W:
    q=s[s.acct==a]; e=q[q.event=='entry']; r=dd(q[(q.event=='rule_block')&q.why.astype(str).str.contains(k)&~q.i.isin(e.i)])
    if n.startswith('bench') or n=='own rule': e=e[e.book.isin(r.book.unique())]        # a filler's rule: against that filler's own admitted trades
    u=np.r_[e.cost,r.cost]; o=r.cost.mean()
    if len(r) and len(e): print(a,n,'refused',len(r),'days',r.day.nunique(),'lost',(r.cost<=0).sum(),'avg %.2f'%o,'| admitted',len(e),'lost',(e.cost<=0).sum(),'avg %.2f'%e.cost.mean(),'| luck %.2f'%np.mean([rng.choice(u,len(r),False).mean()<=o for _ in range(3000)]))
    else: print(a,n,'refused',len(r),'avg %.2f'%o,'admitted',len(e))
z=t[t.book.isin(A)]; kk=lambda a,d0:set(zip(*[z[(z.book==a)&(z.day>=d0)][c] for c in('day','key','t_in','t_out')]))
for a in A: print(a,'since 2 Dec own trades',len(kk(a,'2026-12-02')),'not in m',len(kk(a,'2026-12-02')-kk('conductor_m','2026-12-02')),'missing from it',len(kk('conductor_m','2026-12-02')-kk(a,'2026-12-02')))
def tape(d,key,a,b):
    D=B.day(d); k=D.ix[key]; f=lambda h:sum(int(x)*m for x,m in zip(h.split(':'),(3600,60,1)))-9*3600; i,j=f(a),f(b); w=D.bid[k,i:j+1]
    print('TAPE',d,key[-8:],a,'ask %.2f'%D.ask[k,i],'| best bid %.2f'%np.nanmax(w),'| at',b,'bid %.2f'%D.bid[k,j],'net %.1f'%D.sale(key,i,j),'| Nifty %.1f -> %.1f'%(D.spot[i],D.spot[j]))
for r in [('2026-12-08','spot_orb45','10:0'),('2026-12-22','ts_c20_9y','14:30'),('2026-11-17','c20_9y','13:04'),('2026-12-14','spot_orb45',''),('2026-12-17','apex_edge','11:01')]:
    q=t[(t.day==r[0])&(t.book==r[1])]
    for x in q.itertuples():
        h=pd.to_datetime(x.t_in+19800,unit='s').strftime('%H:%M:%S')
        if h.startswith(r[2]): tape(r[0],x.key,h,pd.to_datetime(x.t_out+19800,unit='s').strftime('%H:%M:%S'))
tape('2026-12-17','NIFTY|OPT|'+t[(t.day=='2026-12-17')&(t.book=='apex_edge')].expiry.iloc[0]+'|25550|CE','11:01:38','11:22:15')
tape('2026-12-14','NIFTY|OPT|2026-12-15|26000|PE','10:03:10','10:05:12')
