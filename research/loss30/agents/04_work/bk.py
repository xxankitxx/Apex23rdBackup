import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import pandas as pd
W='D:/ApexOptions/research/loss30/agents/04_work/'; f=pd.read_pickle(W+'fam.pkl'); f=f[f.period=='last30']; o=[]
V={'spot_dual':'STOP','spot_dual_rg':'KEEP','spot_dual_lvl':'KEEP','lvl_trail':'KEEP','lvl_trail_re':'KEEP'}
for b in ['spot_dual','spot_dual_rg','spot_dual_lvl','lvl_trail','lvl_trail_re','lvl_trail_rx','lvl_trail_rx_c10','lvl_trail_rx_be','lvl_trail_be']:
    x=f[f.book==b]; l=x[x.cost<=0]; dd=x.groupby('day').cost.apply(lambda v:(1+v/100).prod()-1); s=x[(x.dte==0)&(x.vs_avg10>=20)]
    o.append(dict(book=b,trades=len(x),lost=len(l),losing_days=f'{(dd<=0).sum()} of {len(dd)}',avg=round(x.cost.mean(),2),straight=(l.how=='STRAIGHT').sum(),gave_back=(l.how=='UP_10').sum(),dear_lost=l.dear.sum(),stretched_expiry=f'{(s.cost<=0).sum()} of {len(s)} avg {s.cost.mean():.2f}',
      why_straight='expiry: bought at the first touch of the level while Nifty was still falling and the level broke within a minute; other days: the pullback simply went on',why_dear='expiry: bought after a 12-minute break, option already up 20 % or more on its 10-minute average',
      entry_check_today='none on price; only a fresh quote, premium Rs 20 to 600, delta 0.52 or more'+('; after a trailing sale a re-buy must be cheaper' if '_re' in b or '_rx' in b else ''),best_change='refuse expiry buys 20 % over the 10-minute average',effect='+4.1 a day here (hindsight), no better than random refusals over two years',verdict=V.get(b,'STOP')))
B=pd.DataFrame(o); B.to_csv(W+'books.csv',index=False); print(B.iloc[:,:9].to_string())
u=f.sort_values('o').drop_duplicates('buy'); print(u.how.value_counts().to_dict(), u.groupby(u.dte==0).how.value_counts().to_dict())
r=pd.read_csv(W+'rules.csv'); print(r.groupby(['idea','setting','book']).ngroups, r.book.unique(), r.idea.unique())
