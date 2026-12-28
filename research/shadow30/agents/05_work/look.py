import pandas as pd
g=pd.read_csv('xs.csv',low_memory=False); b=g[g.book=='t28_gap']; pd.set_option('display.width',200)
n=g[(g.book=='t28_nohigh')&~g.setup.isin(b.setup)]
c='day time_in time_out rr strike cost peak_bid reason'.split()
n=n.assign(reason=n.reason.str[:45]); print(n[c].to_string())
r=b[~b.setup.isin(g[g.book=='t28_nohigh'].setup)&b.exp]; print('REFUSED'); print(r.assign(reason=r.reason.str[:45])[c].to_string())
r=b[~b.setup.isin(g[g.book=='t28_req'].setup)]; print('REFUSED req'); print(r.assign(reason=r.reason.str[:45])[c].to_string())
r=b[~b.setup.isin(g[g.book=='t28_dur20'].setup)]; print('REFUSED dur'); print(r.assign(reason=r.reason.str[:45])[c].to_string())
d=b.groupby(['day','exp']).cost.agg(['size','sum']).round(1); print(d.T.to_string())
