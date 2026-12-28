from fwd import *
sim.fsm=fsm2; b=base(); out=[]
for d,g in b[b.dte>0].groupby('day'):
    D=B.day(d)
    for r in g.itertuples():
        k=D.ix[B.key(r)]; s=D.sec(r.t_in); n,q,w=exitc(D,k,s,r.rr=='CE',False); f=fsm2(D)*(1 if r.rr=='CE' else -1); j=D.sec(r.t_out); out.append((d,hm(r.t_in),r.reason[8:],w,round(r.cost,1),round(n,1),q-j,round(np.nanmax(f[s:j+1])-f[j],1),round(r.peak_bid,1)))
o=pd.DataFrame(out,columns='day t why w real copy dt give peak'.split()); z=o[o.day>='2026-11-21']; print(z.to_string()); print(z.real.mean(),z['copy'].mean())
