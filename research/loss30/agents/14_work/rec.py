import json,pandas as pd,numpy as np
T=pd.read_pickle('T2.pkl'); T=T[T.book.isin(['apex_edge','spot_orb45'])].copy()
for d,g in T.groupby('day'):
    r=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf8')); r=r.get('books',r)
    for x in g.itertuples():
        q=min(r[x.book]['trades'],key=lambda y:abs(y['t_in']-(y['t_in']//1)+ (pd.Timestamp(d+' '+y['time_in'])-pd.Timestamp(d+' '+x.buy)).total_seconds()) if y.get('t_in') else 9e9) if 0 else min((y for y in r[x.book]['trades'] if y.get('time_out')),key=lambda y:abs((pd.Timestamp(d+' '+y['time_in'])-pd.Timestamp(d+' '+x.buy)).total_seconds()))
        for k,v in dict(ra=q.get('entry_ask'),rb=q.get('exit_bid'),re=q['entry'],rx=q['exit'],sig=q.get('trigger_ltp'),delay=q.get('fill_delay_s')).items(): T.at[x.Index,k]=v
T['rec']=(T.rb/T.ra-1)*100-.3; T['ra_sig']=(T.ra/T.sig-1)*100; T['stop_slip']=np.where(T.reason.str.contains('STOP \(prem'),(T.rx/T.re-1)*100+10,np.nan)
for b,g in T.groupby('book'):
    print(b,'tape result',g.cost.mean().round(2),'recorded quotes',g.rec.mean().round(2),'known',g.rec.notna().sum(),'lost',(g.cost<=0).sum(),(g.rec<=0).sum(),'| differ by >1.5:',(abs(g.rec-g.cost)>1.5).sum(),'| ask over signal mean',g.ra_sig.mean().round(2),'median',g.ra_sig.median().round(2),'>=1%:',(g.ra_sig>=1).sum(),'lost',((g.ra_sig>=1)&(g.rec<=0)).sum(),'avg',g.rec[g.ra_sig>=1].mean().round(2),'| <1% avg',g.rec[g.ra_sig<1].mean().round(2),'| delay',g.delay.mean().round(2),g.delay.max())
    for p,h in g.groupby('period'): print('  ',p,h.rec.mean().round(2),(h.rec<=0).sum(),len(h))
a=T[T.book=='apex_edge']; m=a.z<-1.5; print('knife, recorded quotes: refused',a.rec[m].mean().round(2),(a.rec[m]<=0).sum(),m.sum(),'kept',a.rec[~m].mean().round(2),(a.rec[~m]<=0).sum(),(~m).sum())
print(T[(T.ra_sig>=1)|(abs(T.rec-T.cost)>1.5)][['book','day','buy','rr','sig','re','ra','paid','ra_sig','rec','cost','how']].round(2).to_string(index=False))
o=T[['book','day','buy','ra','rb','rec','sig','ra_sig']].rename(columns=dict(buy='buy_time',ra='ask_in_the_books_record',rb='bid_at_sale_in_the_books_record',rec='result_on_recorded_quotes_pct',sig='signal_price',ra_sig='ask_over_signal_price_pct')).round(2)
L=pd.read_csv('live_trades.csv'); L=L[[c for c in L if c not in o.columns[3:]]].merge(o,on=['book','day','buy_time'],how='left'); L.to_csv('live_trades.csv',index=False); print(len(L))
