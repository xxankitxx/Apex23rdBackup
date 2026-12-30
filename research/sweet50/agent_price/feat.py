import numpy as np
def clean(a):
    a=np.asarray(a,float); ok=~np.isnan(a)
    if not ok.any(): return np.zeros(0)
    i=np.where(ok,np.arange(len(a)),-1); i=np.maximum.accumulate(i); f=np.argmax(ok); i[i<0]=f; return a[i]
def ema(x,n):
    k=2/(n+1); y=x[0]
    for v in x[1:]: y+=k*(v-y)
    return y
def feats(spot,strad,rr,mn,gap):
    p=clean(spot); q=clean(strad); n=len(p); g=1 if rr=='CE' else -1; F={}
    if n<5: return F
    d=np.diff(p); v=np.std(d)+1e-6; lo,hi=p.min(),p.max(); L=p[-1]; R=hi-lo+1e-6
    em=q[-1] if len(q) else np.nan
    F['fromopen']=g*(L-p[0]); F['fromopen/em']=g*(L-p[0])/em
    F['pos']=(L-lo)/R if g>0 else (hi-L)/R
    F['range/em']=R/em
    for w in (3,5,10,15,30,60):
        if n>w: F[f'mv{w}']=g*(L-p[-1-w])/v/np.sqrt(w); F[f'eff{w}']=g*(L-p[-1-w])/(np.abs(d[-w:]).sum()+1e-6)
    F['effday']=g*(L-p[0])/(np.abs(d).sum()+1e-6)
    for w in (15,30,45):
        if n>w:
            h,l=p[:w].max(),p[:w].min(); F[f'or{w}out']=(L-h if g>0 else l-L)/(h-l+1e-6); F[f'or{w}w/em']=(h-l)/em
    F['sinceext']=n-1-(np.argmax(p) if g>0 else np.argmin(p)); F['sinceopp']=n-1-(np.argmin(p) if g>0 else np.argmax(p))
    F['pullback']=((hi-L) if g>0 else (L-lo))/em
    F['meanfold']=g*(L-p.mean())/v; 
    F['ema9_21']=g*(ema(p[-60:],9)-ema(p[-60:],21))/v
    if n>30: F['volr']=np.std(d[-10:])/np.std(d[-30:]); 
    if n>20: F['sqz']=(p[-15:].max()-p[-15:].min())/em; F['late/early']=np.std(d[-15:])/(np.std(d[:15])+1e-6)
    if n>40: F['newhi30']=(L-p[-31:-1].max() if g>0 else p[-31:-1].min()-L)/v
    F['round50']=g*(((L+25)%50)-25); r=(L%100); F['room100']=(100-r) if g>0 else r
    F['crossopen']=int((np.diff(np.sign(p-p[0]))!=0).sum()); F['crossmean']=int((np.diff(np.sign(p-p.mean()))!=0).sum())
    ac=np.corrcoef(d[-31:-1],d[-30:])[0,1] if n>32 else np.nan; F['autoc']=ac
    F['jump']=g*d[-1]/v; F['maxjump10']=np.abs(d[-10:]).max()/v
    F['skew']=g*((d[-30:]>0).mean()-.5)
    if len(q)==n:
        F['str5']=100*(q[-1]/q[max(0,n-6)]-1); F['str15']=100*(q[-1]/q[max(0,n-16)]-1); F['strday']=100*(q[-1]/q[:5].mean()-1); F['str/hi']=100*(q[-1]/q.max()-1); F['str/lo']=100*(q[-1]/q.min()-1); F['str30']=100*(q[-1]/q[max(0,n-31)]-1)
        F['em']=em; F['real/imp']=np.std(d[-60:])*np.sqrt(375)/em
    if gap is not None: F['gapside']=g*gap
    F['min']=mn
    return F
