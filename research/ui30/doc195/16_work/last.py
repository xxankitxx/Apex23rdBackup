# Last small looks, chosen after the results (hindsight). last.py <folder>
from stats16 import *
S=sys.argv[1]; ex="ex_"
for nm in ("r","fut"):
    for h in ("1","2","all"):
        t=T(S,nm,h); a=t.a; N,H,F,h45=t.nm,a["Hd"],a["Fd"],a["held45"]; nev=N&(H==0)&(F==0)&~np.isfinite(a["ageT"]); f=np.isfinite(a["y"]); o=[]
        for lab,m in (("broken, never held",N&(H==0)&(F>=1)),("held 1 in 45 minutes",N&(h45==1)),("held 2",N&(h45==2)),("held 3+",N&(h45>=3)),("strength 40+",N&(a["S"]>=40))): r=t.diff(m,nev,ex); o.append(f"{lab}: held {100*a['y'][m&f].mean():.1f} n {r['n1']} {rg(r,100)}")
        print(nm,h,"against never tested |"," | ".join(o))
(A,C),_,_,D=tables(S,"r"); Z=[np.load(q) for q in sorted(glob.glob(S+"/money_*.npz"),key=lambda q:int(q.rsplit("_",1)[1][:-4]))]; T_=np.concatenate([z["T"] for z in Z]); r=T_[:,0].astype(int); g=lambda n:A[r,C.index(n)].astype(float); v=T_[:,1]; ok=np.isfinite(v)&(g("inside")==0); L=g("named")==1; o=g("out"); u,ix=np.unique(g("day"),return_inverse=True); W=np.random.default_rng(195).multinomial(len(u),np.ones(len(u))/len(u),size=4000).astype("f4")
def est(m,x=v): m=m&np.isfinite(x); p,q=np.bincount(ix[m],x[m],len(u)).astype("f4"),np.bincount(ix[m],minlength=len(u)).astype("f4"); return p.sum()/q.sum(),(W@p)/np.maximum(W@q,1e-9),int(m.sum())
for lab,m in (("levels",L),("ordinary",~L)):
    a,b=v[ok&m&(o==1)].mean(),v[ok&m&(o==0)].mean(); s=(o[ok&m&(o<2)]==1).mean(); print(f"{lab}: visits not over inside their first minute: held {100*s:.1f} in 100; option {a:+.2f} % when it held, {b:+.2f} % when it broke, after charges: pays from {100*-b/(a-b):.1f} in 100; before charges from {100*-(b+.51)/(a-b):.1f}")
H,F,SS=g("Hd"),g("Fd"),g("S"); al=np.isfinite(v); nev=L&(H==0)&(F==0)&~np.isfinite(g("ageT")); e0,q0,_=est(nev&al)
for lo,hi in ((0,20),(20,40),(40,60),(60,101)): e,q,n=est(L&al&(SS>=lo)&(SS<hi)); print(f"   strength {lo} to {hi-1}: {n} bounces bought, a trade {e:+.2f} % ({np.percentile(q,2.5):+.2f} to {np.percentile(q,97.5):+.2f}); against never tested {e-e0:+.2f} ({np.percentile(q-q0,2.5):+.2f} to {np.percentile(q-q0,97.5):+.2f}) z {(e-e0)/(q-q0).std():+.1f}")
t=T(S,"sr","25-71"); a=t.a; f=np.isfinite(a["y"]); print("46 days, to the second: levels held",round(100*a["y"][t.nm&f].mean(),1),"coin",round(100*a["coin"][t.nm&f].mean(),1),"| ordinary held",round(100*a["y"][t.grid&f].mean(),1),"coin",round(100*a["coin"][t.grid&f].mean(),1))
