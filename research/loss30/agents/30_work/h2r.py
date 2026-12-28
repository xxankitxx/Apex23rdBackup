import sys,numpy as np,pandas as pd
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
W='D:/ApexOptions/research/loss30/agents/30_work/'; P=[pd.read_pickle(W+f'h2_{p}.pkl') for p in range(3)]
O=pd.DataFrame(sum((x[0] for x in P),[]),columns='day exp m who s trade c pk'.split()); U=pd.DataFrame(sum((x[1] for x in P),[]),columns='day k book dear v trade'.split()); Z=pd.DataFrame(sum((x[2] for x in P),[]),columns='day m same trade c pk'.split())
have=set(O[O.who==2][O.m!='none'].trade); Q=O[O.trade.isin(have)&(O.m!='none')]
for e in (False,True):
    for m,n in (('b','+20/-10/30'),('f','5 min'),('t','10 min')):
        q=Q[(Q.exp==e)&(Q.m==m)]; a=q[q.who==0]; b=q[q.who>0]; w=lambda x:(100*((x.c<=0)&(x.pk<1)).mean()).round(1); print('expiry' if e else 'normal',n,len(a),'straight real',w(a),'coin',round((w(b[b.who==1])+w(b[b.who==2]))/2,1),'avg real',a.c.mean().round(2),'coin',round((b[b.who==1].c.mean()+b[b.who==2].c.mean())/2,2),'lost',round(100*(a.c<=0).mean(),1),round(100*(b.c<=0).mean(),1))
r=U[U.k=='real']; n=U[U.k=='rand']; print('fell straight all',len(r),round(100*r.v.mean(),1),'random',round(100*n.v.mean(),1),'| dear',r.dear.sum(),round(100*r[r.dear].v.mean(),1),round(100*n[n.dear].v.mean(),1))
F=L.facts(); F=F[F.period=='last30']; key=F.day+F.rr+F.strike.astype(str)+F.t_in.astype(str)
tr=F.assign(key=key).groupby('key').trade.first()
for b in ('apex_edge','spot_orb45','c20_9y','fade_switch','premium_momentum','spot_dc12_t12_first'):
    ks=set(tr.reindex(key[F.book==b]).values); x=r[r.trade.isin(ks)]; y=n[n.trade.isin(ks)]; print(b,len(x),round(100*x.v.mean(),1),'random',round(100*y.v.mean(),1))
x=U[U.k=='rest']; d=x.groupby('day').v.agg(['sum','size']); g=np.random.default_rng(1); s=[(lambda q:q['sum'].sum()/q['size'].sum())(d.iloc[g.integers(0,len(d),len(d))]) for _ in range(2000)]; print('rest after +5 %',len(x),round(x.v.mean(),2),np.percentile(s,[5,95]).round(2))
ks=set(tr.reindex(key[F.book=='apex_edge']).values); q=Z[Z.trade.isin(ks)&Z.same]; q=q[q.pk>=5]; print('random, Pullback exits, up 5 then lost',len(q),round(100*(q.c<=0).mean(),1)); q=Z[(Z.pk>=5)]; print('  whole set',len(q),round(100*(q.c<=0).mean(),1),'| all random lost',round(100*(Z.c<=0).mean(),1),'straight',round(100*((Z.c<=0)&(Z.pk<1)).mean(),1),'up5 lost of all',round(100*((Z.c<=0)&(Z.pk>=5)).mean(),1),'avg',round(Z.c.mean(),2))
