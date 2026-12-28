"""Shrink the estimate to the pair's own outcomes: logit(p') = a + b*logit(p). One weight per trade. Leave one day out."""
import io, contextlib, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    from check import obs
key=[o[0] for o in obs]; days=np.array([k[0] for k in key]); n={k:key.count(k) for k in set(key)}
w=np.array([1/n[k] for k in key]); y=np.array([o[3] for o in obs],float)
p=np.clip(np.array([o[2] for o in obs])/100,.01,.99); L=np.log(p/(1-p))
def fit(m):
    X=np.c_[np.ones(m.sum()),L[m]]; b=np.array([0.,1.]); pr=np.array([0.,.5]); lam=1.0      # light pull to half strength
    for _ in range(50):
        q=1/(1+np.exp(-X@b)); g=X.T@(w[m]*(y[m]-q))-lam*(b-pr); H=(X*(w[m]*q*(1-q))[:,None]).T@X+lam*np.eye(2); s=np.linalg.solve(H,g); b=b+s
        if abs(s).max()<1e-9: break
    return b
allm=np.ones(len(y),bool); out=np.zeros(len(y)); flat=np.zeros(len(y))
for d in sorted(set(days)):
    t=days==d; b=fit(~t); out[t]=1/(1+np.exp(-(b[0]+b[1]*L[t]))); flat[t]=(w[~t]*y[~t]).sum()/w[~t].sum()
br=lambda q,m=allm:(w[m]*(q[m]-y[m])**2).sum()/w[m].sum()
print("unseen day by day, Brier per trade: as shown %.4f  corrected %.4f  flat %.4f"%(br(p),br(out),br(flat)))
u=sorted(set(days)); D=[(br(out,days==d),br(p,days==d),br(flat,days==d)) for d in u]
print("days",len(u),"corrected better than as shown on",sum(a<b for a,b,c in D),"better than flat on",sum(a<c for a,b,c in D))
b=fit(allm); print("a,b",b.round(4).tolist())
print("map",{int(100*x):round(100/(1+np.exp(-(b[0]+b[1]*np.log(x/(1-x)))))) for x in (.1,.3,.5,.7,.9,.97,.99)})
print("corrected bands (each trade once per band, unseen):")
for lo,hi in ((0,.35),(.35,.5),(.5,.65),(.65,.75),(.75,1.01)):
    c={}
    for i in range(len(y)):
        if lo<=out[i]<hi: c.setdefault(key[i],[]).append((out[i],y[i]))
    if c: print("%3d-%3d said %.0f happened %.0f trades %d days %d"%(100*lo,min(100,100*hi),100*np.mean([np.mean([x[0] for x in v]) for v in c.values()]),100*np.mean([v[0][1] for v in c.values()]),len(c),len({k[0] for k in c})))
