import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np
F=L.facts(); x=F[(F.book=='c20_9y')&(F.period=='last30')&(F.how=='STRAIGHT')]; 
for e in (True,False):
    n=0; g=x[(x.expiry==x.day)==e]
    for r in g.itertuples():
        D=L.B.day(r.day); k=D.ix[L.B.key(r)]; s=D.sec(r.t_out); n+=np.nanmax(D.bid[k,s:s+601])>r.ask
    print('expiry' if e else 'other',len(g),'bid back above the buy within 10 min of the sale:',n)
