"""1 and 8 December again: contracts and Greeks with the engine's own reference (the index); the Lab's forward, volatility and learning kept apart for the page's way."""
import sys
from x2_sample import *
P=pickle.load(open('state_first_reading.pkl','rb'));c=P['col'];P['lab_fwd']={}
for d in ('2026-12-01','2026-12-08'):
    lab=fresh();lab.iv_beta,lab._b_sxx,lab._b_sxy=P['b'][d]
    K,Q,mid,exp,F,S,FL,T,t=load(d,'lab');R=np.arange(N)[:,None]
    near=np.sort(np.argsort(np.where(np.isfinite(FL)[:,None],np.abs(K[None]-FL[:,None]),0),1,kind='stable')[:,:6],1);Kn=K[near];cs=Kn>=FL[:,None];otm=iv(np.where(cs,mid[R,near,0],mid[R,near,1]),FL[:,None],Kn,T[:,None],cs)
    beta,drift=np.full(N,np.nan),np.full(N,np.nan)
    for i in range(N):
        if np.isfinite(FL[i]):
            ok=np.isfinite(otm[i])
            if ok.sum()>=2:Lab._iv_learn(lab,t[i],float(FL[i]),float(np.interp(FL[i],Kn[i][ok],otm[i][ok])),float(F[i]),None,None)
        beta[i],drift[i]=lab.iv_beta,lab.iv_drift
    import x2_sample as X2
    old=X2.load;X2.load=lambda q:old(q,'engine')                                     # day_ now prices with the engine's rule
    A=day_(d,fresh());X2.load=old
    i=A[:,1].astype(int);A[:,c.index('beta')]=beta[i];A[:,c.index('drift')]=drift[i];k=A[:,3];j=np.searchsorted(K,k);cs=k>=FL[i];vl=iv(np.where(cs,mid[i,j,0],mid[i,j,1]),FL[i],k,T[i],cs)
    print(d,'rows before',len(P['R'][d]),'after',len(A),'| largest gap Lab forward minus engine forward %.0f'%np.nanmax(np.abs(FL[i]-A[:,10])),'| volatility now, middle and largest %.3f %.3f'%(np.nanmedian(A[:,13]),np.nanmax(A[:,13])))
    P['R'][d]=A;P['lab_fwd'][d]=np.c_[FL[i],vl]
pickle.dump(P,open('state.pkl','wb'))
