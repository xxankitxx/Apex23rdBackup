from lib import *
import sys
X=pd.read_csv('x.csv',low_memory=False); L=set(Q.L30); X=X[X.day.isin(L)&~X.fill&X.cost.notna()]
A='t28_d46 t28_gap t28_dur20 t28_core t28_all t28_nohigh t28_req t28_cheap t28_cheapK'.split()
base=X[X.book=='t28_gap']; dy=lambda b:Q.daily(X[X.book==b].assign(t_in=lambda x:x.k)).round(1)
B0=dy('t28_gap'); print('days vs t28_gap (non-filler trades), differing only')
for b in A:
    d=(dy(b).reindex(sorted(L)).fillna(0)-B0.reindex(sorted(L)).fillna(0)); q=d[d.abs()>.05]; print(b,'day gain %.2f'%d.mean(),'odd %.2f even %.2f'%(d.values[::2].mean(),d.values[1::2].mean()),q.to_dict())
print('delta under .52 on expiry days'); print(X[X.exp&(X.delta_in.abs()<.52)].groupby('book').cost.agg(['size','mean']).round(2).T.to_string())
for b in A:
    z=X[X.book==b]; f=((z.day=='2026-12-24')&(z.time_in<'12:50:33')&(z.time_out>'12:33:28'))|((z.day=='2026-11-13')&(z.time_in<'12:23')&(z.time_out>'11:30')); pk=z.peak_bid; lo=z.cost<=0
    print(b,'fault-hit',f.sum(),z.cost[f].round(1).tolist(),'| losers',lo.sum(),'never up 3 %:',(lo&(pk<3)).sum(),'up 3-10:',(lo&(pk>=3)&(pk<10)).sum(),'up 10+:',(lo&(pk>=10)).sum(),'| best two trades',z.cost.nlargest(2).round(1).tolist(),'sum',z.cost.sum().round(1),'best day',dy(b).max(),dy(b).idxmax())
c='book time_in time_out rr strike entry exit cost peak_bid delta_in reason'.split()
for d,t0,t1,bs in [('2026-11-25','09:20','09:40',['t28_gap','t28_d46','t28_dur20']),('2026-12-04','13:25','13:50',A),('2026-12-02','10:55','11:10',A),('2026-12-22','12:15','12:40',['t28_cheapK','t28_gap']),('2026-11-17','12:20','13:15',['t28_gap','t28_nohigh']),('2026-12-15','09:20','10:00',['t28_gap','t28_nohigh'])]:
    z=X[(X.day==d)&(X.time_in>=t0)&(X.time_in<=t1)&X.book.isin(bs)].sort_values('k'); print(d); print(z.assign(reason=z.reason.str[:40])[c].to_string(index=False))
    M=B.day(d)
    for r in z.drop_duplicates(['strike','rr','time_in']).itertuples(): i,j=M.sec(r.k),M.sec(r.t_out); k=M.ix[B.key(r)]; print('  tape',r.time_in,int(r.strike),r.rr,'ask',round(float(M.ask[k,i]),2),'sold bid',round(float(M.bid[k,j]),2),'best bid',round(float(np.nanmax(M.bid[k,i:j+1])),2),'Nifty',round(float(M.spot[i]),1),round(float(M.spot[j]),1))
