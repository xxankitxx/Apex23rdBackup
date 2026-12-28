import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np, pandas as pd
o=pd.read_pickle('council.pkl')
r=o[(o.day=='2026-12-01')&(o.book=='tp_c20_9y')&(o.time=='12:16:23')].iloc[0]
D=B.day(r.day); k=D.ix['NIFTY|OPT|2026-12-01|25950|CE']; v=D.bid[k,r.i:r.j+3]; print(r.i,r.j,r.held,r.trig,r.bid_out); print([(s,round(float(p),2)) for s,p in enumerate(v) if s>25][:160])
# old days floors by old rule
q=o[(o.day<'2026-11-23')&o.cls.isin(['LATE line','MISSED line, other exit'])]
print(q[['day','time','book','key','entry','reason','held','s','kind','line','bid_at_s','peak_rec','ret']].round(2).to_string())
# fill cost: bid/last at request vs price booked, by reason
o['slip']=(o.out/o.bid_req-1)*100; o['out_vs_bid']=(o.out/o.bid_out-1)*100; o['line_gap']=(o.bid_out/o.line-1)*100
d=o.drop_duplicates(['day','key','tin','reason','out'])
print(d.groupby('reason')[['slip','out_vs_bid','delay']].agg(['size','mean','median']).round(2).to_string())
z=d[d.cls=='agree: line exit on time']; print(z.groupby('reason').line_gap.describe().round(2).to_string())
print('late engine: delay>3s',(d.delay>3).sum()); print(d.sort_values('delay',ascending=False)[['day','time','book','key','reason','delay','trig','out','bid_out','ret']].head(15).to_string())
