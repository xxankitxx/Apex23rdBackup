import pandas as pd; pd.set_option('display.width',330,'display.max_columns',60,'display.max_colwidth',60)
T=pd.read_pickle('T2.pkl'); T=T[T.book!='random_entry']
import json; LIM=json.load(open('lim.json')); T['dear_n']=sum((T[k]>=v).astype(int) for k,v in LIM.items())
c='day exp buy sell rr strike print_price paid prem60 vs_avg10 pos10 slip_pct spread_pct iv_rise level_dear dear_n best t_best worst sold cost nifty_high nifty_low z day_move reason'.split()
print(T[T.how=='STRAIGHT'][['book']+c].round(2).to_string(index=False))
for b in ('apex_edge','spot_orb45','orb_right'): x=T[T.book==b]; print(b,'dear',(x.dear_n>=2).sum(),'lost',((x.dear_n>=2)&(x.cost<=0)).sum(),'avg',x.cost[x.dear_n>=2].mean().round(2),'fair avg',x.cost[x.dear_n<2].mean().round(2),'fair lost',((x.dear_n<2)&(x.cost<=0)).sum(),(x.dear_n<2).sum(),'| spread cost',((x.spread_pct).mean()).round(2),'paid over print avg',x.over_print.mean().round(2),'|>=0.5%:',(x.over_print>=.5).sum(),'<=-0.5%',(x.over_print<=-.5).sum(),'level dear >1:',(x.level_dear>1).sum(),'known',x.level_dear.notna().sum())
print(T[(T.dear_n>=2)&(T.cost<=0)][['book','how']+c].round(2).to_string(index=False))
