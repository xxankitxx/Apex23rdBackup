import sys, glob, warnings, numpy as np, pandas as pd; warnings.filterwarnings('ignore')
W='D:/ApexOptions/research/loss30/agents/16_work/'; sys.path[:0]=['D:/ApexOptions/research/loss30',W]
src=open(W+'test.py').read().split('# 1 learned refusal')[0]; exec(src)
from scipy.special import ndtr
import ext, calendar, time
pd.set_option('display.width',220)
S=[]
for a,b in FOLDS:
    A,B=tr(R,a),tr(R,b); m=HC(**par).fit(A[fc],A.straight); S.append(pd.Series(m.predict_proba(B[fc])[:,1],index=B.index).groupby(B.exp).rank(pct=True))   # ranked inside expiry / other
R['risk']=pd.concat(S).reindex(R.index)
R['dm']=R.cost-R.groupby('day').cost.transform('mean')
print('1b safest fifth (ranked inside expiry and other days)')
for p in ('odd','even','early'):
    for e in (0,1):
        g=R[(R.per==p)&(R.exp==e)]; k=g[g.risk<=.2]; k2=k.drop_duplicates(['day','rr','strike','i']); lo,hi=boot(k.day.values,k.dm.values); z=k.groupby('day').dm.sum()
        print(p,'exp' if e else 'oth','kept',len(k),'buys',len(k2),'days',k.day.nunique(),'avg %.2f all %.2f over random %.2f (%.2f to %.2f) without best day %.2f lost %.0f%% straight %.0f%% winners lost %d'%(k.cost.mean(),g.cost.mean(),k.dm.mean(),lo,hi,(z.sum()-z.max())/len(k),100*(k.cost<=0).mean(),100*k.straight.mean(),((g.risk>.2)&(g.cost>0)).sum()))
        z=k.groupby('day').cost.agg(['mean','size']) 
print('\n3b cut at 60 s if 4 % or more down, other days')
g=R[(R.exp==0)&(R.hold>61)].copy(); g['gain']=g.r61-.3-g.cost; g['ov']=g.gain-g.groupby('day').gain.transform('mean'); c=g[g.r60<=-4]; u=c.groupby(['day','rr','strike','i']).agg(gain=('gain','mean'),ov=('ov','mean'),n=('gain','size'),cost=('cost','mean'),per=('per','first')).reset_index()
print('trades',len(c),'separate buys',len(u),'days',u.day.nunique(),'gain per buy %.2f'%u.gain.mean(),u.groupby('per').agg(n=('gain','size'),gain=('gain','mean'),ov=('ov','mean')).round(2).to_dict('index'),'range',[round(float(x),2) for x in boot(u.day.values,u.gain.values)]); z=u.groupby('day').gain.agg(['sum','size']); print('days better',(z['sum']>0).sum(),'of',len(z),'without best day %.2f'%((z['sum'].sum()-z['sum'].max())/len(u)),'buys better',(u.gain>0).sum())
fb=F.merge(g[['trade','r60','r61','gain']],on='trade'); fb=fb[fb.r60<=-4]; b=fb.groupby('book').agg(n=('gain','size'),days=('day','nunique'),gain=('gain','mean'),better=('gain',lambda v:(v>0).sum()),winners=('cost',lambda v:(v>0).sum())).round(2); print(b[b.n>=8].sort_values('gain').to_string()); print(b.reindex(['apex_edge','spot_orb45','c20_9y']))
print('\nsplit of the loss and what came after')
def bs(Fw,K,T,v,cp): q=v*np.sqrt(T); d=(np.log(Fw/K)+q*q/2)/q; return cp*(Fw*ndtr(cp*d)-K*ndtr(cp*(d-q)))
def iv(p,Fw,K,T,cp):
    lo=np.full(p.shape,.02);hi=np.full(p.shape,1.5)
    for _ in range(30): m=(lo+hi)/2; up=bs(Fw,K,T,m,cp)<p; lo=np.where(up,m,lo); hi=np.where(up,hi,m)
    m=(lo+hi)/2; return np.where((m<.021)|(m>1.49),np.nan,m)
O=[]
for d,g in R[R.per!='early'].groupby('day'):
    D=ext.day(d); fw=np.load(f'D:/ApexOptions/data/research/fastlab/{d}.npz')['fwd']; k=np.array([D.ix[f'NIFTY|OPT|{e}|{int(s)}|{r}'] for e,s,r in zip(g.expiry,g.strike,g.rr)]); i=g.i.values; j=np.minimum(i+g.hold.values.astype(int)+1,23399); ask=D.ask[k,i]; m0=(D.ask[k,i]+D.bid[k,i])/2; m1=(D.ask[k,j]+D.bid[k,j])/2
    F0,F1=fw[np.clip(i-899,0,22500)],fw[np.clip(j-899,0,22500)]; ex=np.array([calendar.timegm(time.strptime(x,'%Y-%m-%d'))-19800+15.5*3600 for x in g.expiry]); T0=np.maximum(ex-D.base-i,60)/31536000; T1=np.maximum(ex-D.base-j,60)/31536000; cp=np.where(g.rr=='CE',1,-1); K=g.strike.values.astype(float); v0,v1=iv(m0,F0,K,T0,cp),iv(m1,F1,K,T1,cp)
    b=lambda Fw,T,v:bs(Fw,K,T,v,cp); n=(D.ask[k,i]-m0+m1-D.bid[k,j])/ask*100+.3
    nx=np.array([np.nanmax(D.bid[kk,jj+1:min(jj+601,23400)])/a*100-100 if jj<23300 else np.nan for kk,jj,a in zip(k,j,ask)]); wx=np.array([np.nanmin(D.bid[kk,jj+1:min(jj+601,23400)])/a*100-100 if jj<23300 else np.nan for kk,jj,a in zip(k,j,ask)])
    O.append(pd.DataFrame(dict(trade=g.trade.values,cost=g.cost.values,spread_fees=-n,index=(b(F1,T0,v0)-b(F0,T0,v0))/ask*100,time=(b(F1,T1,v0)-b(F1,T0,v0))/ask*100,vol=(b(F1,T1,v1)-b(F1,T1,v0))/ask*100,nifty=cp*(D.spot[j]-D.spot[i]),again=nx>.3,again5=nx>5,best_after=nx,worst_after=wx,exp=g.exp.values,how=g.how.values,hold=g.hold.values)))
O=pd.concat(O); O.to_pickle(W+'split.pkl'); G=O.groupby(['exp','how']); print(pd.concat([G.size().rename('n'),G[['cost','spread_fees','index','time','vol','nifty','again','again5']].mean(),G.hold.median().rename('mid_hold'),G.best_after.median(),G.worst_after.median()],axis=1).round(2).to_string())
q=O[O.how=='STRAIGHT']; print('straight sold within 30/60/120/300 s:',[(e,[round(float((q[q.exp==e].hold<=h).mean()),2) for h in (30,60,120,300)]) for e in (0,1)]); f=U.reindex(q.trade); print(f.reason.value_counts(normalize=True).head(8).round(2).to_dict()); print('costs only share of straight',round(float(f.costs_only.mean()),3),'dear share straight v all',round(float(f.dear.mean()),3),round(float(U[U.period=='last30'].dear.mean()),3))
q=q.assign(size=pd.cut(q.cost,[-99,-10,-5,-3,-2,-1,-.5,0])); print(q.groupby(['exp','size']).agg(n=('cost','size'),total=('cost','sum')).round(0).unstack(0).to_string())
