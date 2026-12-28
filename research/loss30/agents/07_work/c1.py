import sys; sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/shadow30/agents/07_work']
import numpy as np,pandas as pd,pickle,math,time; from sim import *; import fwd as W
from math import log,sqrt,erf
Nn=lambda x:.5*(1+erf(x/sqrt(2)))
def bs(s,k,t,v,ce):
    if t<=0 or v<=0: return max(0,(s-k) if ce else (k-s))
    d=(log(s/k)+.5*v*v*t)/(v*sqrt(t)); c=s*Nn(d)-k*Nn(d-v*sqrt(t)); return c if ce else c-s+k
def iv(p,s,k,t,ce):
    lo,hi=.005,3.
    if p<=bs(s,k,t,lo,ce): return np.nan
    for _ in range(40):
        m=(lo+hi)/2; lo,hi=(m,hi) if bs(s,k,t,m,ce)<p else (lo,m)
    return lo
def feats(D,k,s,ce,K,dte):
    T=lambda i:(dte*86400+(6.5*3600-i))/86400/365          # seconds from 09:00 to 15:30
    mid=np.where((D.bid[k]>0)&(D.ask[k]>0),(D.bid[k]+D.ask[k])/2,np.nan); sp=D.spot; o={}
    m=lambda a,i,j:np.nanmean(a[max(0,i):j]) if np.isfinite(a[max(0,i):j]).any() else np.nan
    for w in (180,600):
        v=iv(m(mid,s-w-10,s-w+10),m(sp,s-w-10,s-w+10),K,T(s-w),ce); o[f'fair{w}']=bs(m(sp,s-3,s+1),K,T(s),v,ce) if v==v else np.nan
    a=D.ask[k,s]; o['over180']=(a/o['fair180']-1)*100; o['over600']=(a/o['fair600']-1)*100; g=1 if ce else -1
    f=W.fwd(D); o['basis3']=g*((m(f,s-3,s+1)-m(sp,s-3,s+1))-(m(f,s-190,s-170)-m(sp,s-190,s-170)))
    o['sp150']=g*(m(sp,s-3,s+1)-m(sp,s-153,s-149)); e=fsm(D); o['brk']=g*(e[s]-(np.nanmax(e[s-600:s-2]) if ce else np.nanmin(e[s-600:s-2])))
    for w in (5,10,20,30): o[f'n{w}']=g*(sp[s]-sp[s-w])
    return o
if __name__=='__main__':
    Y=base(); Y['exp']=Y.expiry==Y.day; R=[]
    for d,x in Y.groupby('day'):
        D=B.day(d)
        for r in x.itertuples():
            s=D.sec(r.t_in); ce=r.rr=='CE'; k=D.ix[B.key(r)]; dt=(pd.Timestamp(r.expiry)-pd.Timestamp(d)).days
            R.append(dict(day=d,t_in=r.t_in,s=s,k=k,ce=ce,exp=r.exp,K=r.strike,expiry=r.expiry,cost=r.cost,peak=r.peak_bid,book=r.book,prem120=r.prem120,**feats(D,k,s,ce,float(r.strike),dt)))
    R=pd.DataFrame(R); R.to_pickle('y.pkl'); R['p30']=R.day.isin(Q.L30)
    print(R.groupby(['p30','exp']).cost.agg(['size','mean']))
    for e in (True,False):
        g=R[(R.exp==e)&R.p30]; print('expiry' if e else 'other',len(g)); c=['over180','over600','basis3','sp150','brk','n5','n10','n20','n30','prem120']
        print(g[c].describe().round(1).to_string()); print('rank link with result',g[c+['cost']].corr('spearman').cost.round(2).to_dict())
        for q in ('over180','over600','basis3','sp150','brk','n10'):
            t=pd.qcut(g[q],5,labels=False,duplicates='drop'); z=g.groupby(t).cost.agg(['size','mean',lambda v:(v<=0).sum()]); print(q,[tuple(np.round(v,1)) for v in z.values])
