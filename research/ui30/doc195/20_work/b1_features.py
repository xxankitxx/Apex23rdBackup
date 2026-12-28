"""Two-year bench: for every trade of the pair's own rules on 471 earlier sessions (M/out2/hist.jsonl, middle version, each book alone), the Nifty levels
ahead of the purchase and the option's own levels by the engine's rules, and the seconds of the option during the trade. No result is printed.
    py -3.13 b1_features.py <first day number> <last day number>"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sqlite3,glob,sys,time,pickle,gzip,numpy as np,pandas as pd
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/20_work/'; NB=375; t0=time.time()
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
z=np.load(W+'spotbars.npz'); SD=[str(x) for x in z['days']]; za=z['a'].astype(float); SB={d:za[i] for i,d in enumerate(SD)}
def ff(a):
    ok=np.isfinite(a); ix=np.where(ok,np.arange(len(a)),0); np.maximum.accumulate(ix,out=ix); r=a[ix].astype(float); r[~np.maximum.accumulate(ok)]=np.nan; return r
def mbar(a):
    """minute bars, a missing minute repeats the last close"""
    a=a.T.copy(); c=ff(a[3]); g=~np.isfinite(a[0])
    for i in range(3): a[i,g]=c[g]
    a[3]=c; return a
def anchored(fs,sb):
    """seconds of the index: the future's shape tied to the index's own minute (research/live23dec/M/idx_error.py)"""
    F=fs[:NB*60].reshape(NB,60); w=np.arange(60)/59.; p=F+(sb[0]-F[:,0])[:,None]*(1-w)+(sb[3]-F[:,-1])[:,None]*w; p=np.clip(p,sb[2][:,None],sb[1][:,None]); r=np.arange(NB); a,b=p.argmax(1),p.argmin(1); p[r,a]=sb[1]; p[r,b]=sb[2]; return p.ravel()
def rebuild(o,h,l,c,S,d):
    """seconds of the option inside its own minute bars (research/live23dec/M/sim.py)"""
    w=np.arange(60)/59.; p=o[:,None]+(c-o)[:,None]*w; p=p+d[:,None]*((S-S[:,:1])-(S[:,-1:]-S[:,:1])*w); p=np.clip(p,l[:,None],h[:,None]); r=np.arange(len(o)); ok=np.isfinite(p).all(1); q=np.where(np.isfinite(p),p,0); ih,il=q.argmax(1),q.argmin(1); p[r[ok],ih[ok]]=h[ok]; p[r[ok],il[ok]]=l[ok]; return p.ravel()
def bars(exp,k,rr,day):
    a=np.full((NB,4),np.nan)
    for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(exp,float(k),'call' if rr=='CE' else 'put',day+' 09:15',day+' 15:30')):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: a[m]=v
    return a
def optlevels(raw,sec,i,prior,px):
    """strike_levels.py: day high and low, opening range, last six confirmed swings of each kind, yesterday's high, low, close; split at the price paid"""
    m0=i//60; done=[(m,raw[m,1],raw[m,2]) for m in range(m0) if np.isfinite(raw[m,3])]; ph,pl=[],[]
    for j in range(2,len(done)-2):
        s=[done[x] for x in (j-2,j-1,j+1,j+2)]
        if all(done[j][1]>x[1] for x in s): ph.append(done[j][1])
        if all(done[j][2]<x[2] for x in s): pl.append(done[j][2])
    now=sec[m0*60:i+1]; now=now[np.isfinite(now)]; H=[x[1] for x in done]+([now.max()] if len(now) else []); L=[x[2] for x in done]+([now.min()] if len(now) else [])
    if not H: return None
    lv=[(max(H),'day high'),(min(L),'day low')]+[(a,'swing high') for a in ph[-6:]]+[(a,'swing low') for a in pl[-6:]]
    ob=[x for x in done if x[0]<15]; oh=[x[1] for x in ob]+([now.max()] if m0<15 and len(now) else []); ol=[x[2] for x in ob]+([now.min()] if m0<15 and len(now) else [])
    if oh: lv+=[(max(oh),'OR high'),(min(ol),'OR low')]
    if prior is not None: lv+=[(v,n) for v,n in zip(prior,('prior high','prior low','prior close'))]
    res=sorted({(round(a,2),b) for a,b in lv if a>px*1.001}); sup=sorted({(round(a,2),b) for a,b in lv if a<px*.999},reverse=True); return dict(res=res[:4],sup=sup[:4],room_up_pct=100*(res[0][0]/px-1) if res else None)
rows=[json.loads(x) for x in open(R+'research/live23dec/M/out2/hist.jsonl')]; rows=sorted((r for r in rows if 'skip' not in r and r['day']<='2026-10-16'),key=lambda r:r['day'])
a0,a1=int(sys.argv[1]),int(sys.argv[2]); out=[]; print(len(rows),'sessions')
print('ready',round(time.time()-t0,1),flush=True)
for r in rows[a0:a1]:
    d=r['day']; pdv=[x for x in SD if x<d and np.isfinite(SB[x][:,3]).sum()>=300][-1]; pb=SB[pdv][:365 if pdv>='2026-08-03' else 375]; prev=dict(hi=float(np.nanmax(pb[:,1])),lo=float(np.nanmin(pb[:,2])),close=float(pb[np.isfinite(pb[:,3]),3][-1]))
    f=pd.read_parquet(sorted(glob.glob(R+f'data/research/hist1s/fut_*_x_0_{d}.parquet'))[0],columns=['datetime','close']); s=(pd.to_datetime(f.datetime)-pd.Timestamp(d+' 09:15:00')).dt.total_seconds().to_numpy().astype(int); a=np.full(22501,np.nan); ok=(s>=0)&(s<22501); a[s[ok]]=f.close.to_numpy(float)[ok]
    fs=ff(a); g=np.isfinite(fs); fs[:60]=np.where(g[:60],fs[:60],fs[g][0]); S=anchored(fs,mbar(SB[d])); Sm=S.reshape(NB,60); cache={}
    for book in ('apex_edge','spot_orb45'):
        for t in r[book+':path']:
            k=(t['K'],t['rr']); D=1 if t['rr']=='CE' else -1; i,o=t['i'],t['o']
            if k not in cache:
                raw=bars(r['exp'],*k,d); b=mbar(raw); x=(Sm[:,0]-k[0])/150.; de=1/(1+np.exp(-1.7*x)); de=de if k[1]=='CE' else de-1; sec=rebuild(*b,Sm,de); p=bars(r['exp'],*k,pdv); w=np.isfinite(p[:,3]); cache[k]=(raw,sec,(float(np.nanmax(p[:,1])),float(np.nanmin(p[:,2])),float(p[w,3][-1])) if w.sum()>30 else None)
            raw,sec,prior=cache[k]; sp=float(S[min(i+1,len(S)-1)]); seg=S[:i+1]; hi,lo=float(np.nanmax(seg)),float(np.nanmin(seg))
            L={'day extreme':hi if D>0 else lo,'prev high':prev['hi'],'prev low':prev['lo'],'prev close':prev['close']}
            out.append(dict(day=d,book=book,rr=t['rr'],K=t['K'],i=i,o=o,e=t['e'],x=t['x'],why=t['why'],delta=t['delta'],zero=r['exp']==d,sp=sp,ahead={q:(v-sp)*D for q,v in L.items()},opt=optlevels(raw,sec,i+1,prior,t['e']),prior=prior is not None,path=np.asarray(sec[i+1:o+1],np.float32)))
pickle.dump(out,gzip.open(W+f'bench_{a0:03d}.pkl.gz','wb',compresslevel=4)); print(len(out),'trades',round(time.time()-t0,1),'s'); print('first second equals the price paid in',sum(abs(x['path'][0]-x['e'])<.02 for x in out if len(x['path'])),'of',len(out))
