import pandas as pd
d=pd.read_csv('research/books25dec/trades.csv',low_memory=False); C=.51; d['net']=d.ret-C
def line(n,x):
    p=x[x.peak_ret>=10]; g=p[p.net<=0]
    return f"{n:14} lost {int((x.net<=0).sum()):5}/{len(x):5} net {x.net.mean():+6.2f} over_mid {x.over_mid_pct.mean():5.2f}% spread {x.spread_pct.mean():4.2f}% | up>=10%: {len(p):5} of them lost {len(g):4} ({100*len(g)/max(1,len(p)):.0f}%) | gave back avg {x.gave_back.mean():5.1f}"
u=d.drop_duplicates(['day','rr','strike','t_in','t_out']); print(line('ALL',d)); print(line('distinct',u))
for k in('apex_edge','spot_orb45','c20_9y','ts_c20_9y','noise_brk'): print(line(k,d[d.book==k]))
print('peak then loss, by reason (all books):'); g=d[(d.peak_ret>=10)&(d.net<=0)]; print(g.groupby('reason').agg(n=('net','size'),net=('net','mean'),peak=('peak_ret','mean')).sort_values('n',ascending=False).head(12).round(1).to_string())
b=d.groupby('book').apply(lambda x:pd.Series(dict(n=len(x),days=x.day.nunique(),lost=(x.net<=0).sum(),net=x.net.mean(),over=x.over_mid_pct.mean(),up10=(x.peak_ret>=10).sum(),up10lost=((x.peak_ret>=10)&(x.net<=0)).sum())),include_groups=False)
b['share']=b.up10lost/b.up10; b=b[b.n>=30]; print('worst give-back books'); print(b[b.up10>=15].sort_values('share',ascending=False).head(12).round(2).to_string()); print('dearest entries'); print(b.sort_values('over',ascending=False).head(10).round(2).to_string())
