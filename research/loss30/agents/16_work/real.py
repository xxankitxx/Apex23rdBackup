import sys,glob; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, pandas as pd, time
W='D:/ApexOptions/research/loss30/agents/16_work/'; F=L.facts(); F=F[(F.period=='last30')&(F.how=='STRAIGHT')]; nb=F.groupby('trade').book.agg(lambda s:(len(s),','.join(sorted(s)[:4])))
U=F.drop_duplicates('trade'); fa=lambda r:(r.day in('2026-11-13',) and 135<=r.minute<=190) or (r.day=='2026-12-24' and r.minute>=195 and r.minute<=340)
U=U[~U.apply(fa,axis=1)]; n=U[U.expiry!=U.day].nsmallest(40,'cost').drop_duplicates(['day','rr','minute']).head(5); x=U[U.expiry==U.day].nsmallest(40,'cost').drop_duplicates(['day','rr','minute']).head(5)
live=[F[F.book==b].nsmallest(5,'cost') for b in ('apex_edge','spot_orb45','c20_9y')]; dear=U[U.dear].nsmallest(60,'cost').drop_duplicates(['day','rr','minute']).iloc[5:10]
for nm,g in (('worst normal',n),('worst expiry',x),('Pullback',live[0]),('Opening range',live[1]),('c20_9y',live[2]),('dear',dear)):
    print('\n==',nm)
    for r in g.itertuples():
        D=L.B.day(r.day); i=D.sec(r.t_in); j=D.sec(r.t_out); k=D.ix[L.B.key(r)]; s=1 if r.rr=='CE' else -1; b=lambda q:(D.bid[k,min(i+q,j+1)]/D.ask[k,i]-1)*100; nf=lambda q:s*(D.spot[i+q]-D.spot[i])
        print(r.day,time.strftime('%H:%M:%S',time.gmtime(r.t_in+19800)),int(r.strike),r.rr,'books',nb[r.trade],'ask',r.ask,'bid out',round(float(D.bid[k,min(j+1,24599)]),2),'cost',round(r.cost,1),'hold s',j-i,r.reason,'| slip',round(r.slip_pct,1),'spr',r.spread_pct,'prem60',r.prem60,'avg10',r.vs_avg10,'pos',r.pos10,'dear_n',r.dear_n)
        print('    bid % at 5,10,15,30,45,60,120,180:',[round(float(b(q)),1) for q in (5,10,15,30,45,60,120,180)],'Nifty for the side -60,-15,15,30,60,120:',[round(float(nf(q)),1) for q in (-60,-15,15,30,60,120)],'best bid in the hour after buy %.1f'%((np.nanmax(D.bid[k,i+1:min(i+3600,23100)])/D.ask[k,i]-1)*100),'| why',str(r.why)[:150])
