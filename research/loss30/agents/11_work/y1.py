import sys,warnings,numpy as np,pandas as pd; warnings.filterwarnings('ignore'); sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/shadow30/agents/11_work']; import tools as L
from lib import C,SEC,bracket,nifx,net
B=L.B; O='D:/ApexOptions/research/loss30/agents/11_work/'
def direct(D,k,i,p,dn=5,up=1,T=1800):
    b=D.bid[k,i+1:min(i+1+T,B.N-3)]; r=(b/p-1)*100; r=np.where(b>0,r,np.nan); a=np.nonzero(r<=-dn)[0]; u=np.nonzero(r>=up)[0]; a=a[0] if len(a) else 9e9; u=u[0] if len(u) else 9e9
    return (1 if a<u else 0),(a if a<u else np.nan)          # 1 = fell 5 % before it was ever 1 % up; seconds it took
def dearm(D,k,i,sig):                                         # sig = price at the signal
    l=D.ltp[k]; w=l[max(0,i-600):i+1]; return (l[i]/l[i-60]-1)*100,(l[i]/np.nanmean(w)-1)*100,(D.ask[k,i]/sig-1)*100,(D.ask[k,i]-D.bid[k,i])/((D.ask[k,i]+D.bid[k,i])/2)*100
def bad(d,s): t=s+32400; return (d=='2026-11-13' and 41400<=t<=44580) or (d=='2026-12-24' and (45180<=t<=46200 or t>=53280))
if __name__=='__main__':
    R=[]
    for d in L.ALL:
        D=B.day(d); P=C(D); av={r:dict(P.t[r]) for r in('CE','PE')}
        for s in range(SEC(9,26),SEC(15,0),20):
            sp=D.spot[s]
            if not sp>0 or bad(d,s): continue
            for r in('CE','PE'):
                K0=int(np.floor(sp/50)*50) if r=='CE' else int(np.ceil(sp/50)*50); K=next((q for q in((K0,K0-50,K0+50) if r=='CE' else (K0,K0+50,K0-50)) if q in av[r]),None)
                if K is None: continue
                k=av[r][K]; i=s+1
                if not (D.ask[k,i]>0 and D.bid[k,i]>0 and D.ltp[k,s]>=20 and D.ltp[k,i-60]>0): continue
                g=1 if r=='CE' else -1; a=D.ask[k,i]; di,ds=direct(D,k,i,a); q=[d,P.dte==0,s,r,K,k,a,g*(sp-D.spot[s-60]),*dearm(D,k,i,D.ltp[k,s]),di,ds]
                for f in(lambda:nifx(D,k,i,g,12,12,10800,True),lambda:nifx(D,k,i,g,12,12,180),lambda:bracket(D,k,i),lambda:(net(D,k,i,i+600),i+600)):
                    c,j=f(); pk=(np.nanmax(D.bid[k,i:j+1])/D.ltp[k,i]-1)*100; q+=[c,pk,j-i]
                R.append(q)
    cols='day exp s rr K k ask nifty60 prem60 vs_avg10 slip_pct spread_pct direct dsec'.split()+[a+b for a in('tr','fs','br','t10') for b in('','_pk','_h')]
    Y=pd.DataFrame(R,columns=cols); Y.to_pickle(O+'y.pkl'); print(len(Y),Y.day.nunique())
    LIM=dict(prem60=4.72,vs_avg10=8.14,slip_pct=.3,spread_pct=.26); Y['dn']=sum((Y[k]>=v).astype(int) for k,v in LIM.items()); Y['dear']=Y.dn>=2; Y['per']=np.where(Y.day.isin(L.L30),'last30','early16')
    N=dict(tr="12-pt stop and trail (random_entry's)",fs='12/12 points, 3 min (fade_switch)',br='+20/-10 %, 30 min (Pullback)',t10='sold after 10 min')
    for (p,e),x in list(Y.groupby(['per','exp']))+[((p,'all'),x) for p,x in Y.groupby('per')]:
        print('==',p,'expiry' if e is True else 'normal' if e is False else 'all',len(x),'dear %.0f%%'%(100*x.dear.mean()),{k:'%.0f%%'%(100*(x[k]>=v).mean()) for k,v in LIM.items()},'DIRECT %.1f%% (after %.0f s)'%(100*x.direct.mean(),x.dsec.median()),'dear %.1f fair %.1f'%(100*x[x.dear].direct.mean(),100*x[~x.dear].direct.mean()))
        for k,n in N.items():
            l=x[k]<=0; st=l&(x[k+'_pk']<1); print(f"   {n:40} avg {x[k].mean():+.2f} lost {100*l.mean():.0f}% straight {100*st.mean():.0f}% of trades {100*st.sum()/l.sum():.0f}% of losers | 5%+ then lost {100*(l&(x[k+'_pk']>=5)).mean():.0f}% | hold {x[k+'_h'].median()/60:.1f} | dear {x[x.dear][k].mean():+.2f} fair {x[~x.dear][k].mean():+.2f}")
