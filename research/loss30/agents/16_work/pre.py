"""Per distinct real trade and 4 matched random buys (same contract, within 15 min): facts before, path after. Parts by day range."""
import warnings; warnings.filterwarnings('ignore')
import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, pandas as pd, calendar,time
from scipy.special import ndtr
a,b=int(sys.argv[1]),int(sys.argv[2]); W='D:/ApexOptions/research/loss30/agents/16_work/'
F=L.facts(); F=F[~F.book.str.startswith('conductor')|True]; U=F.drop_duplicates('trade')
OFF=np.arange(-60,61,5); rng=np.random.default_rng(16)
def iv(p,Fw,K,T,cp):
    p,Fw,K,T,cp=np.broadcast_arrays(p,Fw,K,T,cp); lo=np.full(p.shape,.02); hi=np.full(p.shape,1.5); q=np.sqrt(np.maximum(T,1e-9))
    for _ in range(26):
        m=(lo+hi)/2; d1=(np.log(Fw/K)+m*m*T/2)/(m*q); v=cp*(Fw*ndtr(cp*d1)-K*ndtr(cp*(d1-m*q))); up=v<p; lo=np.where(up,m,lo); hi=np.where(up,hi,m)
    m=(lo+hi)/2; return np.where((m<.021)|(m>1.49)|~np.isfinite(p)|~np.isfinite(Fw),np.nan,m*100)
def common(r,i0):   # r = bid % vs ask by second after buy (index0 = 1 s after); returns (net,peak) for 3 plain exits, sold 1 s after the trigger
    out=[]
    for tp,sl,h in ((20,-10,1800),(12,-6,600),(1e9,-1e9,300)):
        x=r[:h]; hit=(x>=tp)|(x<=sl); j=int(np.argmax(hit)) if hit.any() else len(x)-1; e=min(j+1,len(r)-1); out+= [r[e]-.30, np.nanmax(r[:e+1]), e+1]
    return out
import ext as X
O=[]; skipped=0
for d in L.ALL[a:b]:
    D=X.day(d); Z=np.load(f'D:/ApexOptions/data/research/fastlab/{d}.npz',allow_pickle=True); fm,fw,fbq,faq,opt,Ks=Z['fmid'],Z['fwd'],Z['fbq'],Z['faq'],Z['opt'],list(Z['K']); ex=str(Z['expiry'])
    hw=Z['hw']; w=Z['w']/Z['w'].sum()
    u=U[U.day==d]
    if not len(u): print(d,'no trades'); continue
    if d in(L.ALL[a],L.L30[0]):   # alignment check
        k=D.ix[L.B.key(next(u.itertuples()))]; r0=next(u.itertuples()); o=opt[:,Ks.index(int(r0.strike)),0 if r0.rr=='CE' else 1,0]
        print(d,ex,r0.expiry,[(lag,round(float(np.mean(o[2000:20000]==D.bid[k,2900+lag:20900+lag])),3)) for lag in (-2,-1,0,1)])
    R=[]
    for r in u.itertuples():
        i=D.sec(r.t_in); k=D.ix.get(L.B.key(r)); 
        if k is None or i>22900: skipped+=1; continue
        j1,j2=(int(min(i+q,23000)) for q in rng.integers(60,1801,2)); m0,m1=X.mirror(D,i,r.strike,r.rr,r.expiry),X.mirror(D,j1,r.strike,r.rr,r.expiry)
        if m0 is None or m1 is None: skipped+=1; continue
        R.append((r.trade,0,i,k,r.rr,r.strike,r.expiry)); R.append((r.trade,1,j1,k,r.rr,r.strike,r.expiry)); R.append((r.trade,2,j2,k,r.rr,r.strike,r.expiry)); R.append((r.trade,3,i,m0[2],m0[1],m0[0],r.expiry)); R.append((r.trade,4,j1,m1[2],m1[1],m1[0],r.expiry))
    T=pd.DataFrame(R,columns='trade rnd i k rr strike expiry'.split()); i=T.i.values; k=T.k.values; s=np.where(T.rr=='CE',1,-1); n=len(T)
    ii=np.clip(i[:,None]-1+OFF,0,24599); ff=np.clip(ii-899,0,22500); mid=(D.bid+D.ask)/2
    m=mid[k[:,None],ii]; sp=D.spot[ii]; fu=fm[ff]; fo=fw[ff]; T['day']=d; T['px_ask']=D.ask[k,i]
    kk=np.array([Ks.index(int(x)) if int(x) in Ks else -1 for x in T.strike]); cp=np.where(T.rr=='CE',0,1)
    om=opt.mean(3)[ff,np.maximum(kk,0)[:,None],1-cp[:,None]]; om[(kk<0)|(T.expiry!=ex)]=np.nan
    Tx=np.array([calendar.timegm(time.strptime(x,'%Y-%m-%d'))-19800+15.5*3600 for x in T.expiry])[:,None]-(D.base+ii); v=iv(m,fo,T.strike.values[:,None],np.maximum(Tx,60)/31536000,s[:,None])
    base=12
    for nm,A in (('sp',s[:,None]*(sp-sp[:,[base]])),('fu',s[:,None]*(fu-fu[:,[base]])),('op',(m/m[:,[base]]-1)*100),('iv',v-v[:,[base]]),('ot',(om/om[:,[base]]-1)*100)):
        for c,o in enumerate(OFF): T[f'{nm}{o}']=A[:,c].astype(np.float32)
    T['iv0']=v[:,base]; T['basis']=s*(fu[:,base]-sp[:,base]); T['fwdlead']=T.basis-s*np.nanmedian((fm[:,None][np.clip(ff[:,[0]]-np.arange(0,600,20),0,22500),0]-D.spot[np.clip(ii[:,[0]]-np.arange(0,600,20),0,24599)]),1)
    # facts one second before
    p=i-1
    def back(x,h): return x[np.maximum(p-h,0)]
    for h in (5,15,120,300,900,1800): T[f'b_sp{h}']=s*(D.spot[p]-back(D.spot,h)); 
    T['b_fu5']=s*(fm[np.clip(p-899,0,22500)]-fm[np.clip(p-904,0,22500)]); T['b_fu15']=s*(fm[np.clip(p-899,0,22500)]-fm[np.clip(p-914,0,22500)])
    for h in (5,15,30,60,120,300): T[f'b_op{h}']=(mid[k,p]/mid[k,np.maximum(p-h,0)]-1)*100
    bq,aq=D.bidq[k,p],D.askq[k,p]; T['b_imb']=(bq-aq)/(bq+aq); fi=np.clip(p-899,0,22500); T['b_fimb']=s*(fbq[fi]-faq[fi])/(fbq[fi]+faq[fi])
    T['b_spread']=(D.ask[k,p]/D.bid[k,p]-1)*100; T['b_px']=D.ask[k,p]; T['b_min']=(p-900)/60
    T['b_age']=D.age[k,p]; T['b_dte']=(pd.to_datetime(T.expiry)-pd.Timestamp(d)).dt.days; T['b_mny']=s*(D.spot[p]-T.strike)
    vol=[];hi=[];rg=[];up=[]
    for q,kq in zip(p,k):
        x=D.spot[max(q-600,900):q+1]; z=x[::5]; vol.append(np.nanstd(np.diff(z)) if len(z)>5 else np.nan); rg.append(np.nanmax(x)-np.nanmin(x) if len(x) else np.nan)
        y=mid[kq,max(q-600,900):q+1]; hi.append((mid[kq,q]/np.nanmean(y)-1)*100); up.append((mid[kq,q]-np.nanmin(y))/max(np.nanmax(y)-np.nanmin(y),.05))
    T['b_vol']=vol; T['b_rng10']=rg; T['b_avg10']=hi; T['b_pos10']=up
    x=hw[np.clip(fi,0,22500)]; y=hw[np.clip(fi-60,0,22500)]; T['b_hw60']=s*np.nansum((x/y-1)*w,1)*1e4
    sh=np.full(24600,np.nan); sl_=sh.copy(); q0=D.spot[900:]; sh[900:]=np.fmax.accumulate(q0); sl_[900:]=np.fmin.accumulate(q0); dh,dl=sh[p],sl_[p]; T["b_dayhi"]=np.where(s>0,dh-D.spot[p],D.spot[p]-dl); T["b_dayrng"]=dh-dl
    C=[]; G=[]
    HS=(10,20,30,45,60,61,90,120,121,180,181,300,301)
    for q,kq in zip(i,k):
        r=(D.bid[kq,q+1:min(q+1802,24599)]/D.ask[kq,q]-1)*100; r=r.astype(float)
        pk=np.maximum.accumulate(np.nan_to_num(r,nan=-99)); C.append(common(r,q)); G.append([r[min(h,len(r))-1] for h in HS]+[pk[min(h,len(r))-1] for h in (30,60,120,180)])
        # also peak ask premium above the signal ask within 60 s is taken from px at test time
    T[["c1","p1","e1","c2","p2","e2","c3","p3","e3"]]=np.array(C); T[[f'r{h}' for h in HS]+['k30','k60','k120','k180']]=np.array(G)
    CF=[]
    for q,kq in zip(i,k):
        a0=D.ask[kq,q]; y=D.ask[kq,q+1:q+61]/a0; o=[]
        for x in (1.005,1.01,1.02):
            h=y>=x
            if not h.any(): o+=[-1,np.nan,np.nan]; continue
            t=q+2+int(np.argmax(h)); an=D.ask[kq,t]; r=((D.bid[kq,t+1:min(t+1802,24599)]/an-1)*100).astype(float); o+=[t-q,(an/a0-1)*100,common(r,t)[0]]
        CF.append(o)
    T[[f'{z}{x}' for x in ('05','10','20') for z in ('cf_t','cf_up','cf_c')]]=np.array(CF)
    for h in (60,120,180): T[f'nif{h}']=s*(D.spot[np.minimum(i+h,24599)]-D.spot[i])
    f32=T.select_dtypes('float64').columns; T[f32]=T[f32].astype(np.float32); O.append(T.drop(columns='k'))
P=pd.concat(O); P.to_pickle(W+f'ev_{a}.pkl'); print("no opposite option:",skipped,a,b,P.shape,round(P.memory_usage(deep=True).sum()/1e6))
