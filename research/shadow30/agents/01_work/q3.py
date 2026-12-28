"""tape drift: what the option did after apex_edge's +20 % sale, against any other moment an option of the family was up 20 %; and the bracket on identical random buys"""
from an import *
import bench as B
o=[]
T=pd.concat([Q.t30(),Q.early()])
x=T[T.reason.astype(str).str.startswith('TARGET')&T.book.isin(['edge_bracket_only','edge_breakout','apex_edge'])].drop_duplicates(['day','rr','strike','t_in'])
x['w']=np.where(x.day.isin(Q.L30),'30','16')
print(x.groupby('w').after10_end.agg(['size','mean','median']).round(2)); print('apex only',x[x.book=='apex_edge'].groupby('w').after10_end.agg(['size','mean','median']).round(2))
for pn,(ds,H) in P.items():
    a,b=H['R|bracket'],H['R|trail'];k=['day','i','rr','K','sd'];m=a[a.day.isin(ds)].merge(b[b.day.isin(ds)],on=k,suffixes=('','_b'));d=(m.cost-m.cost_b);s=d.groupby(m.day).sum().values;q=s[rng.integers(0,len(s),(2000,len(s)))].sum(1)/len(m)
    print(pn,'identical random buys: bracket minus 12-point trail/lock %+.2f a trade (%+.2f to %+.2f)'%(d.mean(),np.percentile(q,5),np.percentile(q,95)),len(m))
