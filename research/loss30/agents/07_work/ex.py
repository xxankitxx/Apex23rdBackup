from c1 import *
Y=pd.read_pickle('y.pkl'); Y['hm']=[time.strftime('%H:%M:%S',time.gmtime(t+19800)) for t in Y.t_in]; Y['p30']=Y.day.isin(Q.L30)
N=Y[~Y.exp]; print(N[N.over180>=1.0].sort_values('over180')[['day','hm','K','ce','over180','over600','basis3','n30','peak','cost','book']].round(2).to_string())
P=Y[Y.p30]; pk=pd.concat([P[P.exp&(P.peak<1)&(P.cost<=0)].nsmallest(5,'cost'),P[P.exp&(P.cost<=0)].nlargest(5,'over180'),P[~P.exp&(P.peak<1)&(P.cost<=0)].nsmallest(4,'cost'),P[~P.exp&(P.cost<=0)].nlargest(5,'over180'),P[P.exp].nlargest(4,'cost')]).drop_duplicates(['day','t_in']); O=[-300,-180,-120,-60,-30,-10,-3,0,3,10,20,30,60,120,300]
for r in pk.sort_values('day').itertuples():
    D=B.day(r.day); f=W.fwd(D); g=lambda a,i:a[r.s+i]
    print(r.day,r.hm,int(r.K),'CE' if r.ce else 'PE','exp' if r.exp else 'norm',f'net {r.cost:.1f} peak {r.peak:.1f} over180 {r.over180:.1f} basis3 {r.basis3:.1f}'); print('  sec  ',' '.join(f'{o:7d}' for o in O)); print('  ask  ',' '.join(f'{g(D.ask[r.k],o):7.1f}' for o in O)); print('  bid  ',' '.join(f'{g(D.bid[r.k],o):7.1f}' for o in O)); print('  nifty',' '.join(f'{g(D.spot,o)%1000:7.1f}' for o in O)); print('  fwd-n',' '.join(f'{g(f,o)-g(D.spot,o):7.1f}' for o in O))
R=[]
for r in Y[~Y.exp].itertuples():                 # would the two-year (minute close) reading have seen the same thing?
    D=B.day(r.day); dt=(pd.Timestamp(r.expiry)-pd.Timestamp(r.day)).days; T=lambda i:(dt*86400+(23400-i))/86400/365; z=(r.s//60)*60-1
    v=iv(D.ltp[r.k,z-180],D.spot[z-180],r.K,T(z-180),r.ce); R.append(100*(D.ltp[r.k,z]/bs(D.spot[z],r.K,T(z),v,r.ce)-1) if v==v else np.nan)
n=Y[~Y.exp].assign(om=R); print('minute reading: link with second reading',round(n[['om','over180']].corr('spearman').iloc[0,1],2),'link with result last30',round(n[n.p30][['om','cost']].corr('spearman').iloc[0,1],2)); g=n[n.p30&(n.om>=1.5)]; print('refused by minute reading',len(g),(g.cost<=0).sum(),g.cost.mean())
