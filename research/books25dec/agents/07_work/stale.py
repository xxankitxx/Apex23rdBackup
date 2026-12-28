import pandas as pd,numpy as np
d=pd.read_csv('tr.csv',low_memory=False); z=d[~d.duplicated(['day','key','t_in','t_out'])&(d.ta2>0)&(d.tb2>0)]
def show(z,n):
    for side,q,p,l,sg in(('BUY',z.ea,z.entry,z.ta2,1),('SALE',z.xb,z.exit,z.tb2,-1)):
        o=sg*(p/q-1)*100; nx=sg*(l/q-1)*100; other=z.eb if sg==1 else z.xa; 
        beyond=o>0; past=sg*(p-other)<0; ins=~beyond&~past
        g=np.where(beyond,p,q); 
        print(n,side,'n',len(z),*[f"| {a}: {m.mean()*100:.0f}% of trades, quote 2 s later worse by {nx[m].mean():+.2f}%, print worse by {o[m].mean():+.2f}%" for a,m in(('print outside, worse than quote',beyond),('inside',ins),('print better than far side',past))],
          f"| all: saved quote kind by {nx.mean():+.3f}, guarded (worse of print and quote) kind by {(sg*(l/g-1)*100).mean():+.3f}")
show(z,'ALL')
for b in('spot_dc12_t12_first','spot_dc12_t12','apex_edge','spot_orb45','c20_9y','s03_recruit','fade_switch','p05_adaptive','n02_ctl_mr'): show(d[(d.book==b)&(d.ta2>0)&(d.tb2>0)],b)
