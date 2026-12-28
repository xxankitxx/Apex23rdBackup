# one row per trade with my own features. part = 0..3
import sys,json; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd
from scipy.special import ndtr
P=int(sys.argv[1]); days=L.ALL[P::4]; F=L.facts(); F=F[F.day.isin(days)]
F=F[['day','book','rr','strike','expiry','dte','t_in','t_out','hold_min','cost','peak_bid','how','reason','ep_type','period','trade','vs_avg10','prem60','prem300','iv_rise','spread_pct','slip_pct','over_mid_pct','iv_in','delta','minute']].copy()
def bs(s,k,t,v,ce):
    q=v*np.sqrt(t); d=(np.log(s/k)+.5*q*q)/q; c=s*ndtr(d)-k*ndtr(d-q); return np.where(ce,c,c-s+k)
def iv(p,s,k,t,ce):
    lo=np.full(len(p),.005); hi=np.full(len(p),3.); bad=~(p>bs(s,k,t,lo,ce))
    for _ in range(40):
        m=(lo+hi)/2; u=bs(s,k,t,m,ce)<p; lo=np.where(u,m,lo); hi=np.where(u,hi,m)
    lo[bad|~np.isfinite(p)]=np.nan; return lo
def ff(a):
    return pd.Series(a).ffill().to_numpy()
out=[]
for d in days:
    b=json.loads(open(f'D:/ApexOptions/data/paper/{d}.json','rb').read()); b=b.get('books',b); raw=[]
    for k,v in b.items():
        if isinstance(v,dict):
            for t in v.get('trades',[]):
                if not t.get('t_in'): continue
                s=t.get('signal_trig') or {}; f=t.get('signal') or {}
                raw.append((k,round(t['t_in'],2),s.get('z'),s.get('r15'),s.get('sigma15'),f.get('z'),t.get('trigger_t'),t.get('entry'),t.get('entry_ask'),t.get('entry_bid'),t.get('exit'),t.get('exit_bid')))
    raw=pd.DataFrame(raw,columns='book k zt r15t sig15 zf trig_t r_entry r_ask r_bid r_exit r_xbid'.split()).drop_duplicates(['book','k'])
    x=F[F.day==d].copy(); x['k']=x.t_in.round(2); x=x.merge(raw,on=['book','k'],how='left').drop(columns='k')
    D=L.B.day(d); sp=ff(D.spot); T=[D.ix.get(f"NIFTY|OPT|{r.expiry}|{int(r.strike)}|{r.rr}",-1) for r in x.itertuples()]; x['row']=T; x=x[x.row>=0].copy(); T=x.row.to_numpy()
    if not len(x): print(d,'no rows'); continue
    a=(x.t_in.astype(int)-D.base).to_numpy(); z=(x.t_out.astype(int)-D.base).to_numpy(); tt=pd.to_numeric(x.trig_t,errors='coerce').to_numpy(float); s=np.where(np.isfinite(tt),tt-D.base,a-1).astype(int); s=np.minimum(s,a); x['a']=a; x['z_']=z; x['s']=s
    mid={}; lt={}; ak={}; bd={}
    for r in set(T):
        B_,A_=ff(D.bid[r]),ff(D.ask[r]); lt[r]=ff(D.ltp[r]); ak[r]=A_; bd[r]=B_; mid[r]=np.where((B_>0)&(A_>0),(A_+B_)/2,np.nan)
    N=len(sp); g=lambda M,i:np.array([M[r][min(max(j,0),N-1)] for r,j in zip(T,i)])
    ce=(x.rr=='CE').to_numpy(); K=x.strike.to_numpy(float); dte=(pd.to_datetime(x.expiry)-pd.Timestamp(d)).dt.days.to_numpy(); tau=lambda i:np.maximum((dte*86400+23400-i)/86400/365,1e-7)
    def m_(arr,i,w=5):  # mean of last w seconds, known at i
        return np.array([np.nanmean(arr[r][max(0,j-w+1):j+1]) if np.isfinite(arr[r][max(0,j-w+1):j+1]).any() else np.nan for r,j in zip(T,i)])
    S=lambda i,w=5:np.array([np.nanmean(sp[max(0,j-w+1):j+1]) for j in i])
    askin=g(ak,a); x['ask1']=askin
    for w in (60,180,300,600):
        v=iv(m_(mid,a-w,20),S(a-w,20),K,tau(a-w),ce); fair=bs(sp[a],K,tau(a),v,ce); x[f'over{w}']=(askin/fair-1)*100
    v0=iv(m_(mid,a,5),S(a,5),K,tau(a),ce); v3=iv(m_(mid,a-300,5),S(a-300,5),K,tau(a-300),ce); v1=iv(m_(mid,a-60,5),S(a-60,5),K,tau(a-60),ce)
    x['div300']=(v0-v3)*100; x['div60']=(v0-v1)*100; x['nifty5']=(sp[a]-sp[np.maximum(a-300,0)])*np.where(ce,1,-1)
    m0=g(mid,a); x['avg10']=[(p/np.nanmean(mid[r][max(900,j-600):j])-1)*100 if j>930 else np.nan for p,r,j in zip(m0,T,a)]
    x['up300']=(m0/g(mid,a-300)-1)*100
    x['cost1']=(g(bd,z+1)/g(ak,a+1)-1)*100-.3; x['cost0']=(g(bd,z)/g(ak,a)-1)*100-.3; x['costr']=(x.r_xbid/x.r_ask-1)*100-.3
    # B: level cross
    q=[]
    for r,j,c in zip(T,s,ce):
        dd=1 if c else -1; lo=max(900,j-2700); w=sp[lo:j+1]; w=np.where(np.isfinite(w),w,np.nan)
        if len(w)<60: q.append((np.nan,)*3); continue
        e=lo+int(np.nanargmax(w*dd)); o=lo+int(np.nanargmin(sp[lo:e+1]*dd)); seg=(sp[o:e+1]-sp[j])*dd; u=np.flatnonzero(seg<=0)
        if e>=j-5 or not len(u): q.append((np.nan,(sp[e]-sp[o])*dd,0)); continue
        c0=o+int(u[-1]); q.append(((lt[r][j]/lt[r][c0]-1)*100,(sp[e]-sp[o])*dd,(j-c0)/60))
    q=np.array(q,float); x['dl'],x['imp'],x['dl_min']=q[:,0],q[:,1],q[:,2]
    x['zspot']=np.nan; out.append(x)
O=pd.concat(out); O.to_pickle(f'D:/ApexOptions/research/loss30/agents/28_work/f{P}.pkl'); print(len(O),O[['cost','costr','cost0','cost1','over180','div300','dl','avg10','up300','zt','zf']].describe().round(2).to_string())
