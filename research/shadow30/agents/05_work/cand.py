import pandas as pd,numpy as np,json
X=pd.read_csv('x.csv',low_memory=False); X=X[~X.fill]
P=X[X.ep_type=='SPOT-PULLBACK'].copy(); pj=P.pb.map(json.loads); P['ext_px']=pj.map(lambda v:v['ext_px']); P['origin']=pj.map(lambda v:v['origin']); P['rng']=pj.map(lambda v:v['rng']); P['f']=pj.map(lambda v:v['f'])
P['setup']=P.day+'|P|'+P.rr+'|'+P.ext_px.round(1).astype(str)
E=X[X.ep_type=='SPOT-RETEST'].copy(); E['setup']=E.day+'|R|'+E.rr+'|'+E.trigger_t.round(0).astype(int).astype(str)
g=pd.concat([P,E]).sort_values('trigger_t'); g.to_csv('xs.csv',index=False)
A='t28_d46 t28_gap t28_dur20 t28_core t28_all t28_nohigh t28_req t28_cheap t28_cheapK'.split()
print('setups P',P.setup.nunique(),'R',E.setup.nunique())
base=g[g.book=='t28_gap']
for b in A:
    z=g[g.book==b]; s=set(z.setup); bs=set(base.setup)
    for l in (True,False):
        for e in (True,False):
            k=base[base.setup.isin(s)&(base.l30==l)&(base.exp==e)]; r=base[~base.setup.isin(s)&(base.l30==l)&(base.exp==e)]; n=z[~z.setup.isin(bs)&(z.l30==l)&(z.exp==e)]
            f=lambda q:f"{len(q):3} lost {int((q.cost<=0).sum()):3} avg {q.cost.mean():+6.2f} gross {q.ret.mean():+6.2f}"
            if len(r) or len(n): print(b,'L30' if l else 'E16','EXP' if e else 'NOR','| kept',f(k),'| refused',f(r),'| new',f(n))
# contract differences
m=base.merge(g[g.book.isin(['t28_d46','t28_cheapK'])],on='setup',suffixes=('','_o'))
for b in ('t28_d46','t28_cheapK'):
    z=m[(m.book_o==b)&(m.strike!=m.strike_o)]; print(b,'same setup, other strike',len(z),'base',z.cost.mean().round(2),'book',z.cost_o.mean().round(2),'delta',z.delta_in.abs().mean().round(2),z.delta_in_o.abs().mean().round(2),'entry',z.entry.mean().round(0),z.entry_o.mean().round(0), 'L30 only', z[z.l30].cost.mean().round(2),z[z.l30].cost_o.mean().round(2),int(z.l30.sum()))
