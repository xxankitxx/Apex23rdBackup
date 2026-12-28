import numpy as np,pickle,os,warnings,sys,re,time
warnings.simplefilter('ignore'); R='D:/ApexOptions/research/'; W=R+'live24dec/agents/13_work/'; C=.51; rng=np.random.default_rng(13); ND=60
T,seen=pickle.load(open(W+'t.pkl','rb')); V=T['c20_9y']
def ff(x):
    x=np.asarray(x,float); i=np.where(np.isfinite(x)&(x>0),np.arange(len(x)),0); np.maximum.accumulate(i,out=i); return x[i]
def book(bid,sp,s,e,ce,exp):   # the Leader's (ts) main exits, simplified: stop 15, Nifty give-back 25/40, floors, +60 or stall, clock, 15:20
    end=min(s+(900 if exp else 5400),21900); 
    if end<=s+5: return np.nan,0
    b=bid[s+1:end+1]; q=sp[s+1:end+1]*(1 if ce else -1); n=np.arange(len(b)); pk=np.maximum(np.maximum.accumulate(b),e); g=pk/e-1; r=b/e-1
    lastpk=np.maximum.accumulate(np.where(b>=pk,n,0)); give=np.maximum.accumulate(q)-q
    if exp: fl=np.where(g>=.6,.7*g,np.where(g>=.15,np.maximum(.02,.2*g),-9)); ex=r>=.6
    else:
        u=(g-.25)/.25; fl=np.where(g<.08,-9,np.where(n-lastpk>=120,np.maximum(.02,.55*g),np.where(g<.25,.02,np.where(g<.5,np.maximum(.02,g*(.45+.25*u)),.7*g))))
        ex=(n>=900)&(g<.08)&(abs(r)<.04)
    fl=np.maximum.accumulate(fl); hit=(r<=-.15)|(give>=(25 if exp else 40))|(r<=fl)|ex; k=np.argmax(hit) if hit.any() else len(b)-1
    return 100*(b[min(k+1,len(b)-1)]/e-1),k
out=[]; t00=time.time(); miss=[]
for d in sorted({t['day'] for t in V}):
    f=R+f'itm5dec/out/opt_{d}.npz'; g=R+f'reprice7dec/out/spot_{d}.npz'
    if not(os.path.exists(f) and os.path.exists(g)): miss.append((d,sum(t['day']==d for t in V))); continue
    z=np.load(f,allow_pickle=True); K=[int(x) for x in z['K']]; L=z['ltp']; B=z['bid']; A=z['ask']; t0=float(z['t_open']); sp=ff(np.load(g)['spot']); N=min(len(L),len(sp)); op=sp[np.isfinite(sp)][0]; ca={}
    def col(k,c):
        if (k,c) not in ca: ca[k,c]=tuple(ff(x[:N,K.index(k),c]) for x in (L,B,A))
        return ca[k,c]
    for t in [t for t in V if t['day']==d]:
        s=int(round(t['t0']-t0)); c=0 if t['side']=='CE' else 1; k=int(t['k']); sg=1 if c==0 else -1; h=int(t['hold']); r=dict(t)
        if k not in K or not 0<s<N: miss.append((d,t['tin'],k)); continue
        l,b,a=col(k,c); r['tape']=l[s]; r['dayMv']=sg*(sp[s]/op-1)*100; off=k-sp[s]; e=t['e']
        def fix(l,s): return [100*(l[s+m*60]/l[s]-1) if s+m*60<min(N,21900) else np.nan for m in (5,10,15,30)]
        r['fix']=fix(l,s); r['own']=100*(l[min(s+h,N-1)]/l[s]-1); r['bk']=book(b,sp,s,a[s],c==0,t['exp'])[0]
        r['c60']=(l[s+60]/e-1)*100 if s+60<N else np.nan; r['late']=100*(t['x']/l[s+60]-1) if h>60 and s+60<N else np.nan
        hi=19500 if t['exp'] else 20700; Q=[]
        for u in rng.integers(1200,hi,ND*2):
            if len(Q)>=ND: break
            kk=int(round((sp[u]+off)/50)*50)
            if kk not in K or u+h>=N: continue
            l2,b2,a2=col(kk,c)
            if not(l2[u]>5 and a2[u]>5): continue
            Q.append([100*(l2[u+h]/l2[u]-1),*fix(l2,u),book(b2,sp,u,a2[u],c==0,t['exp'])[0],100*(l2[u+h]/l2[u+60]-1) if h>60 else np.nan])
        r['R']=np.array(Q) if Q else np.full((1,7),np.nan); out.append(r)
print('secs %.0f'%(time.time()-t00),'trades on tape',len(out),'of',len(V),'missing',miss)
pickle.dump(out,open(W+'bench.pkl','wb'))
