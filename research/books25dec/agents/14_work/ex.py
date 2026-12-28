import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
pd.set_option('display.width',240,'display.max_rows',200,'display.max_columns',40,'display.max_colwidth',34)
R=pd.read_pickle('R2.pkl'); R['T']=pd.to_datetime(R.t_in+19800,unit='s').dt.strftime('%H:%M:%S'); R['X']=pd.to_datetime(R.t_out+19800,unit='s').dt.strftime('%H:%M:%S')
c=['day','book','T','X','strike','rr','buy_ask','peak_bid','sell_bid','real_net','reason']
K=R[R.book.isin(['c20_9y','c20_8x'])&(R.since<=15)&(R.strike==R.p_strike)&(R.buy_ask>R.p_sell_bid*1.02)].sort_values('real_net'); print(K[c+['p_sell_bid','p_real_net','gap']].head(10).to_string())
# worst runs of consecutive losses inside 60 min
for b in('s03_recruit','n06_ctl_breadth','fade_switch','spot_dc12_t12_first','p05_adaptive','n01_ctl_price'):
    x=R[R.book==b]; best=None
    for d,g in x.groupby('day'):
        v=g.real_net.values
        for s in range(len(v)):
            e=s
            while e<len(v) and v[e]<=0 and g.i.values[e]-g.i.values[s]<=3600: e+=1
            if e>s and (best is None or v[s:e].sum()<best[0]): best=(v[s:e].sum(),d,s,e)
    g=x[x.day==best[1]].iloc[best[2]:best[3]]; print('\n',b,best); print(g[c].to_string())
q=R[R.book=='s03_recruit'].groupby('day').agg(n=('mid','size'),mid=('mid','sum'),net=('real_net','sum')); print(q.sort_values('net').head(4)); print('days before costs up',(q.mid>0).sum(),'after',(q.net>0).sum())
r=R[(R.book=='random_entry')&(R.rr!=R.p_rr)&(R.gap<=15)]; print(len(r),r.day.nunique(),(r.real_net>0).sum())
d=pd.read_pickle('rec.pkl'); d=d[d.book=='fade_switch'].sort_values('t_in'); d['pe']=d.groupby('day').ep.shift(); d['pr']=d.groupby('day').rr.shift(); print('fade_switch FADE<->FOLLOW',pd.crosstab([d.pe,d.ep],d.rr!=d.pr))
import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); 
f=R[R.book=='fx_c20_9y']; f=f.assign(v=(f.gap>=0)&(f.gap*60<59)&f.p_real_net.notna()); f2=f.groupby('v').real_net.agg(['size','mean','sum',lambda z:(z>0).sum()]); print(f2)
# mark by the same test for the twins with re-buys
