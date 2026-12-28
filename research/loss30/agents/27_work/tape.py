import sys;sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/loss30/agents/27_work']
import tools as L,numpy as np,pandas as pd,pickle
from eng import *
BK=['apex_edge','orb_right','c20_9y','s03_recruit','n06_ctl_breadth','fade_switch','spot_dc12_t12','t28_fill','spot_dual','random_entry']
part=int(sys.argv[1]); days=L.ALL[part::3]; rng=np.random.default_rng(27+part); rows=[]; diag=[]; HS=[]; chk=[]
for d in days:
    z=np.load(f'D:/ApexOptions/research/itm5dec/out/opt_{d}.npz',allow_pickle=True); Ks=z['K'].astype(float); B=z['bid'];A=z['ask']; exp=str(z['expiry'])==d
    sp=L.B.day(d).spot[900:900+22501].astype(float); f=np.flatnonzero(np.isfinite(sp)&(sp>0)); idx=np.clip(np.searchsorted(f,np.arange(22501),'right')-1,0,None); sp=sp[f[idx]]; P=(B,A,sp,Ks)
    for t in range(600,20701,900):     # half gap by distance from the money, for the two-year prices
        at=round(sp[t]/50)*50
        for r in (0,1):
            for off in range(-400,401,50):
                j=int((at+off*(1 if r==0 else -1)-Ks[0])//50)
                if 0<=j<len(Ks) and B[t,j,r]>0 and A[t,j,r]>0: HS.append((exp,off,(A[t,j,r]-B[t,j,r])/2,(A[t,j,r]+B[t,j,r])/2))
    for b in BK:
        T=[r for r in L.legs(b,d) if r.get('expiry',str(z['expiry']))==str(z['expiry'])]; miss=len(L.legs(b,d))-len(T)
        if not T: 
            if miss: chk.append((d,b,miss,0,0)); 
            continue
        ti=np.array([r['a']-900 for r in T]);to=np.array([r['z']-900 for r in T]); s=np.array([1 if r['rr']=='CE' else -1 for r in T]);K=np.array([float(r['strike']) for r in T]);c=np.array([r['cost'] for r in T])
        ok=(ti>0)&(to<22490)&(to>=ti); ti,to,s,K,c=(v[ok] for v in (ti,to,s,K,c))
        if not len(ti): continue
        g=price(P,'0','own',ti,to,s,K,exp); e=g[0]/g[1]*100-.30; chk.append((d,b,miss+int((~ok).sum()),len(e),float(np.nanmax(np.abs(e-c)))))
        # split of the result
        j=np.round((K-Ks[0])/50).astype(int); M=(B+A)/2; r=np.where(s>0,0,1); o=1-r
        a0,a1,b0,b1=M[ti,j,r],M[to,j,r],M[ti,j,o],M[to,j,o]; ask=A[ti,j,r]
        for n in range(len(ti)): diag.append((d,b,exp,c[n],((a1-a0)-(b1-b0))[n]/2,((a1-a0)+(b1-b0))[n]/2,g[0][n]-(a1-a0)[n],ask[n],to[n]-ti[n],(sp[to]-sp[ti])[n]*s[n]))
        at=np.round(sp[ti]/50)*50; off=(K-at)*s
        for (i,x) in SET+HOLD:
            if i in BASE: k,xo=chain(ti,to,x,1,0); bi,bx=BASE[i]
            else: k,xo=np.arange(len(ti)),to; bi,bx=i,x
            if not len(k): continue
            for dl in (0,2,5):
                g=price(P,bi,bx,ti[k]+dl,np.minimum(xo+dl,22499),s[k],K[k],exp)
                for n in range(len(k)): rows.append((d,b,i,x,'real',dl,exp,ti[k][n],xo[n],s[k][n],*(float(v[n]) for v in g[:5]),g[5]))
            if len(k)>60: continue_draws=3
            else: continue_draws=10
            for w in range(continue_draws):
                h=xo-ti[k]; t0=(300+rng.random(len(k))*np.maximum(20700-300-h,1)).astype(int); at2=np.round(sp[t0]/50)*50
                g=price(P,bi,bx,t0,np.minimum(t0+h,22499),s[k],at2+off[k]*s[k],exp)
                for n in range(len(k)): rows.append((d,b,i,x,'rand',w,exp,t0[n],t0[n]+h[n],s[k][n],*(float(v[n]) for v in g[:5]),g[5]))
C='day book idea x kind draw exp ti to s gross money kind_money bv sv n'.split()
R=pd.DataFrame(rows,columns=C); 
for c in ('gross','money','kind_money','bv','sv'): R[c]=R[c].astype('float32')
for c in ('day','book','idea','kind'): R[c]=R[c].astype('category')
R['x']=R.x.astype(str).astype('category')
R.to_pickle(f'D:/ApexOptions/research/loss30/agents/27_work/tape{part}.pkl'); pickle.dump((diag,HS,chk),open(f'D:/ApexOptions/research/loss30/agents/27_work/diag{part}.pkl','wb')); print(len(R)); k=pd.DataFrame(chk,columns='d b miss n maxdiff'.split()); print(k.groupby('b')[['miss','n']].sum(),k.maxdiff.max(),(k.maxdiff>.05).sum())
