"""Check 1: made-up days. The same options, seconds and spreads, but every one-second step goes up or down by a coin (a fair game: no direction, no memory).
The same break rule, the same purchases, four versions of the control. What shows here is the method's own error.   py e1_madeup.py FROM TO SEED"""
from core import *; from breaks_rule import ups
import pickle
a,z,seed=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); t0=time.time(); rg=np.random.default_rng([seed,a]); out=[]; DD=strike_days()
for day in DD[a:z]:
    w=Week(day); keys=sorted({x[1] for x in up_events(day,w)}); s=np.arange(w.N)
    for k in keys:
        b,ak,m,age=w.q(k); p=k.split('|'); lt=w.L[:,w.K.index(int(p[3])),0 if p[4]=='CE' else 1].astype(float); ok=np.isfinite(m)
        st=np.zeros(w.N); st[1:]=np.where(ok[1:]&ok[:-1]&(np.minimum(m[1:],m[:-1])>=5),m[1:]/m[:-1]-1,0.); f=1+rg.choice((-1.,1.),w.N)*np.clip(st,-.1,.1)
        mm=np.where(ok,np.cumprod(f)*m[ok][0],np.nan); r=mm/m; r=np.where(m>=5,r,np.nan); B,A=b*r,ak*r; ag=np.where(np.isfinite(r),age,9999)
        rel=np.where(np.isfinite(lt)&(age<=5),lt/m,np.nan); px=np.where(np.abs(rel-1)<.05,mm*rel,np.nan)
        R,G=outcomes(B,A,mm,ag,day); mv=move(mm,ag,60); win=(s>=FIRST-1)&(s<=LAST-1)&np.isfinite(mv)&np.isfinite(R).all(0)&(np.nan_to_num(mm)>=5)
        ev=sorted({t for t,l,nm,_ in ups(px) if not(nm=='OR high' and t<900)}); el=np.flatnonzero(win&~recent(ev,w.N)); me=mv[el]; lastt=-10**9
        for t in ev:
            if t-lastt<180: continue
            lastt=t
            for d,kind in ((t,0),(t+60,1)):
                if d>=w.N or not win[d]: continue
                x=mv[d]; q=np.abs(me-x)<=max(.2,.1*abs(x)); j=el[q]
                cA=G[:,j].mean(1) if len(j)>=30 else np.full(3,np.nan)
                j=j[j>d+601]; pick=[]; 
                while len(j) and len(pick)<5: pick.append(j[0]); j2=j[j>=pick[-1]+60]; j=j2
                jl=el[q]; jl=jl[jl>d+601]
                c1=G[:,pick[0]] if pick else np.full(3,np.nan); c5=G[:,pick].mean(1) if pick else np.full(3,np.nan); cn=G[:,jl].mean(1) if len(jl)>=30 else np.full(3,np.nan)
                out.append((DD.index(day),k[-2:]=='CE',w.expiry==day,kind,len(pick),*G[:,d],*cA,*c1,*c5,*cn))
np.save(W+f'mk_{seed}_{a:02d}.npy',np.array(out,np.float32)); print(a,z,seed,'made-up breaks',len(out),round(time.time()-t0,1),'s')
