from lib29 import *
M,Z=load(); z,o,n=Z['z'],Z['o'],Z['n']; days=Z['days'].astype(str); b,al=share(o,n); M['share']=b; M['alpha']=al.mean(1); keep=~np.isin(days,OUT); u=(M.use&(M.chdays>=10)).values; print('usable',M.use.sum(),'10+',u.sum())
# groups that move together
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
c=np.corrcoef(z[u]).astype('f4'); D=np.clip(1-(c+c.T)/2,0,2); np.fill_diagonal(D,0); q=linkage(squareform(D,checks=False),'average'); print('groups moving together .9/.7/.5:',[int(fcluster(q,x,'distance').max()) for x in(.1,.3,.5)]); del c,D
lab=M[u][K+['chg','chdays','old','new','share','alpha','gain']].reset_index(drop=True); res={}
for nm,dy in(('all',np.ones(30,bool)),('no3',keep)):
    for t,X in(('GAIN',z[u]),('GAIN capped 10',np.clip(z[u],-10,10)),('BEYOND TRADING LESS',al[u]),('MAKES MONEY',n[u]),('MAKES MONEY capped 10',np.clip(n[u],-10,10))):
        r=test(X[:,dy],t+' '+nm,lab); res[t,nm]=r; print(r.head(7).round(3).to_string())
r=res['GAIN','all']; s=r[r.pass10]; print('\nGAIN survivors',len(s),'| old loses >5 a day',(s.old<-5).sum(),'| old loses >2',(s.old<-2).sum(),'| new still negative',(s.new<0).sum(),'| by agent',s.groupby('ag').size().to_dict()); print(s.groupby('book').size().sort_values(ascending=False).head(15).to_dict())
f=lambda x:set(map(tuple,x[x.pass10][K].values)); g=f(r)&f(res['GAIN','no3'])&f(res['BEYOND TRADING LESS','all'])&f(res['BEYOND TRADING LESS','no3']); print('pass gain and beyond trading less, with and without 3 days',len(g)); [print('   ',x,lab.set_index(K).loc[x][['old','new','gain','chdays']].round(1).to_dict() if False else '') for x in list(g)[:40]]
s=r[(r.pass10)&(r.new>0)]; print('survivors with new>0'); print(s.head(25).round(3).to_string())
calm=(lab.old>-2).values; print('\nbooks not losing over 2 a day',calm.sum()); r=test(z[u][calm],'GAIN calm books',lab[calm]); print(r.head(10).round(3).to_string()); r=test(z[u][calm][:,keep],'GAIN calm books no3',lab[calm]); print(r.head(6).round(3).to_string())
u2=M.use.values; test(z[u2],'GAIN, all usable incl few changed days',M[u2][K].reset_index(drop=True),NB=20000,B=2000)
M.to_pickle(H+'M30b.pkl'); pd.to_pickle(res,H+'res.pkl')
