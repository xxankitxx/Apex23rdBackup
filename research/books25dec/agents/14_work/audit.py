import pandas as pd,numpy as np
pd.set_option('display.width',230,'display.max_rows',300,'display.max_columns',40,'display.max_colwidth',60)
d=pd.read_pickle('rec.pkl').sort_values(['day','book','t_in']); g=d.groupby(['day','book'])
for c in ('t_out','rr','strike','exit','ret','best_spot','xtrig','reason','n'): d['p_'+c]=g[c].shift()
d['gap']=d.t_in-d.p_t_out; d['tgap']=d.trig-d.p_t_out; d['T']=pd.to_datetime(d.t_in+19800,unit='s').dt.strftime('%H:%M:%S')
print('overlap (buy before last sale):',(d.gap<0).sum())
q=d[(d.gap>=0)]
cc=q[q.c_cool.fillna(60)>=60]
v=cc[(cc.tgap.fillna(cc.gap)<59.5)]
print('books with 60 s cooldown: re-buys',len(cc),'violations',len(v)); print(v.groupby('book').size()); print(v[['day','book','T','rr','gap','tgap','p_reason']].head(20))
# council
co=q[q.why.str.startswith('COUNCIL')]
v=co[co.tgap.fillna(co.gap)<58]
print('council re-buys',len(co),'under 58 s',len(v)); print(v.groupby('book').agg(n=('gap','size'),days=('day','nunique'),ming=('tgap','min')))
print(v.groupby(v.p_reason.str[:40]).size().sort_values().tail(30)); print(v[['day','book','T','rr','p_rr','gap','tgap','p_reason','p_ret','ret','ep']].drop_duplicates(['day','T','rr']).to_string())
v.to_pickle('v_council.pkl')
