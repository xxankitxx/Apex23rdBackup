import hdr, pandas as pd, numpy as np
D=pd.read_pickle('D.pkl.gz'); D['hi5']=D.hi.round(5)>=5; D['cost']=D.paid_per_unit*D.qty
print([c for c in D.columns if 'full' in c or c in('hi','lo','best_net','qty')])
for b in ('apex_edge','spot_orb45','conductor','noise_brk','ts_c20_9y','random_entry'):
    y=D[(D.book==b)&(D.st=='seen')]; l=y[(y.res<0)&y.hi5]; f=l.best_net_full.astype(float); pc=100*f/l.cost
    print(b,'| lost after +5 %',len(l),'| whole quantity could be sold above cost at some second',int((f>0).sum()),'| at +4 % net or better',int((pc>=4).sum()),'| no full-size second',int(f.isna().sum()),'| sum of their results Rs',round(l.res.sum()))
