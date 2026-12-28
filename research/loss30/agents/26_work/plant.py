# hidden rules of known size: does the same forward method find them?
from lib import *; import os,json
T0=time.time(); cand=[c for c in WIDE if c[:2]=='w.' and '=' not in c and X[c][di>=W0].notna().mean()>.9 and X[c].nunique()>200]
A=X[WIDE].values; ds=list(range(S_WIDE,len(DAYS))); fn='plant.txt'; have=open(fn).read() if os.path.exists(fn) else ''; made=0; seed=0; und=0; mx=30
base=None
while made<6:
    seed+=1; r=np.random.default_rng(seed); u,v=r.choice(cand,2,replace=False); k=np.ones(len(M),bool)
    for c in (u,v): k&=(X[c]>X[c].quantile(.55)).values if r.random()<.5 else (X[c]<X[c].quantile(.45)).values
    sh=np.average(k[di>=W0],weights=W[di>=W0]); byday=np.array([k[di==d].mean() for d in range(W0,len(DAYS))])
    if not .12<sh<.3 or (byday>.02).mean()<.8: continue     # must occur on most days
    made+=1
    for E in (1,2,4):
        for mod in ('LR','GB'):
            tag=f'rule{made} +{E} {mod}'
            if tag+' ' in have or (mod=='GB' and made>3): continue
            if 200-(time.time()-T0)<mx*1.3: und+=1; continue
            a=time.time(); c=cost+E*(k-sh); y=target('SIZE',c); s=np.full(len(M),np.nan); q=np.full((len(DAYS),3),np.nan)
            for b in range(0,len(ds),7):
                te=np.isin(di,ds[b:b+7]); x,z=fit(A,y,np.isfinite(y)&~re&(di>=W0)&(di<ds[b]),te,mod); s[te]=z; q[ds[b:b+7]]=np.percentile(x,[50,80,90])
            m=money(s,c); D,T=account(s,q[:,1],ds,c); ka=list(aucs(s,k*1.).values()); wa=list(aucs(s,(c>0)*1.).values()); P,TP=account(np.where(k,1.,0.),np.full(len(DAYS),.5),ds,c)
            line_=f'{tag} | {u} x {v} share {sh:.2f} | recovers rule AUC {np.nanmean(ka):.2f} | won AUC {rng(wa)} | top tenth less all {rng(m[:,0]-m[:,1])} | top fifth account avg {c[T].mean():.2f} on {len(T)}, day {D.mean():.2f} | knowing the rule: avg {c[TP].mean():.2f} on {len(TP)}, day {P.mean():.2f}'
            open(fn,'a').write(line_+'\n'); mx=max(mx*.7,time.time()-a)
print('UNDONE',und) if und else print('ALLDONE')
