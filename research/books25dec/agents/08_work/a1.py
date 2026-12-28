import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, datetime as dt
T=B.trades(); a=T[T.book=='apex_edge']; g=a[(a.peak_bid>=5)&(a.net<=0)]
h=lambda t:dt.datetime.fromtimestamp(t).strftime('%H:%M:%S')
for r in g.itertuples(): print(r.day,h(r.t_in),h(r.t_out),r.rr,int(r.strike),'dte',r.dte,'buy',r.entry,'net',r.net,'real',r.real_net,'peak',r.peak_bid,'at',round(r.t_peak,1),'hold',r.hold_min,'aft10',r.after10,r.after10_end,r.reason[:28],'|',r.why[:110])
e=T[T.book=='edge_bracket_only']; print(len(e), e.day.nunique())
u=pd.concat([a,e]).sort_values(['day','t_in']); u['k']=u.day+u.rr+u.strike.astype(str)+(u.t_in//20).astype(int).astype(str); u=u.drop_duplicates('k'); print('union',len(u),(u.peak_bid>=5).sum(),((u.peak_bid>=5)&(u.net<=0)).sum())
print(e.reason.str[:14].value_counts())
