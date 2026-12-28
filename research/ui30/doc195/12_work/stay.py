import pandas as pd
d=pd.read_csv('out_all.csv'); x=d[d.fwd_out_s>0]
print('longest single stay',x.fwd_longest.max(),'median of the longest stay per trade',x.fwd_longest.median(),'total per trade median',x.fwd_out_s.median(),'max',x.fwd_out_s.max())
print(x.sort_values('fwd_longest',ascending=False)[['day','who','rr','strike','fwd_longest','fwd_out_s','pct']].head(4).to_string())
