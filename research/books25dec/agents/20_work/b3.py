import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np
T=B.trades(); s=T.groupby('book')[['ret','net','real_net']].sum().round(0)
print(s.loc[['apex_edge','spot_orb45','c20_9y','p05_adaptive','s03_recruit','spot_pb45','fx_c20_9y','edge_bracket_only','random_entry']] if 'random_entry' in s.index else s.loc[['apex_edge','spot_orb45','c20_9y','p05_adaptive','s03_recruit','spot_pb45','fx_c20_9y']])
print('random-like',[b for b in s.index if 'rand' in b])
e=T[T.dte==0]
for b in('fx_c20_9y','c20_9e','c20_9y'): q=e[e.book==b]; print('10 expiry',b,len(q),round(q.net.sum()),round(q.real_net.sum()))
a=T[T.book=='apex_edge'];b=T[T.book=='edge_bracket_only'];p=T[T.book=='spot_pb45']
k=lambda t:set(zip(t.day,t.strike,t.rr,t.t_in.round(0)))
sh=k(b)&k(p); f=lambda t:t[[x in sh for x in zip(t.day,t.strike,t.rr,t.t_in.round(0))]].real_net.mean()
print('08 shared',len(sh),'pb45',round(f(p),2),'bracket',round(f(b),2)); u=p[p.peak_bid>=5]; print('   pb45',len(p),'up5',len(u),'lost',(u.real_net<=0).sum())
x=T[(T.book=='spot_ft_prem10')&(T.day.isin(['2026-12-14','2026-11-06','2026-11-30']))]; print('11',x[['day','hold_min','ret','reason']].sort_values('hold_min').tail(4).to_string())
r=T[(T.day=='2026-12-08')&(T.book.isin(['apex_edge','spot_orb45']))]; print(r[['book','strike','rr','entry','ask','ret','real_net']].to_string())
