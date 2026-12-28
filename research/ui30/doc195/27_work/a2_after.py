# agent 07, other route: books25dec/px archive (not itm5dec), MIDDLE of bid and ask (no last-price bounce), one event per contract and side in 300 s
# design fixed before looking: came back = mid touches level again within 300 s; control = same contract, random second 09:30-15:20, level the same % behind
# day low: engine's own 'day low' DOWN records; change of mid from event second to +600 s; control = same contract random seconds
import hdr; from hdr import *
import numpy as np
P=R+"data/paper/"; X=R+"research/books25dec/px/"
fs=sorted(glob.glob(P+"strikes_2026-*.jsonl")); rng=np.random.default_rng(27)
out=[];low=[]
T0=time.time()
for f in fs:
    day=f[-16:-6]
    if not os.path.exists(X+day+".npz"): print("no px",day); continue
    z=np.load(X+day+".npz"); K={str(k):i for i,k in enumerate(z["keys"])}; A=z["a"]; G=z["age"]; base=int(z["base"])
    M={}
    def mid(k):
        if k not in M:
            i=K[k]; b=A[i,:,1].astype(float); a=A[i,:,3].astype(float); m=np.where((b>0)&(a>=b)&(G[i]<=5),(a+b)/2,np.nan); M[k]=(m,A[i,:,0].astype(float),G[i])
        return M[k]
    last={}; llow={}
    for line in open(f,encoding="utf-8"):
        e=json.loads(line); k=e["key"]
        if k not in K: continue
        s=int(e["t"])-base
        if s<960 or s>=900+370*60: continue
        if e["label"].startswith("OR") and s<1800: continue
        up=e["dir"]=="UP"; m,l,g=mid(k)
        if e["label"]=="day low" and not up and s<900+365*60:
            if s-llow.get(k,-9999)>=60:
                llow[k]=s
                if np.isfinite(m[s]) and np.isfinite(m[s+600]):
                    c=rng.integers(1200,900+365*60,20); c=c[np.isfinite(m[c])&np.isfinite(m[c+600])]
                    if len(c): low.append((day,k,s,100*(m[s+600]/m[s]-1),float(np.mean(100*(m[c+600]/m[c]-1))),100*(l[s+600]/e["px"]-1)))
        if s-last.get((k,up),-9999)<300: continue
        last[(k,up)]=s
        w=m[s+1:s+301]
        if np.isfinite(w).sum()<200 or not np.isfinite(m[s]): continue
        lv=e["level"]; beyond=(m[s]/lv-1)*(1 if up else -1)
        if beyond<=0: continue                       # mid not beyond the level at all: not a break on the middle price
        back=bool(np.nanmin(w)<=lv) if up else bool(np.nanmax(w)>=lv)
        c=rng.integers(1800,900+365*60,8); cc=[]
        for q in c:
            if not np.isfinite(m[q]): continue
            v=m[q+1:q+301]
            if np.isfinite(v).sum()<200: continue
            L=m[q]/(1+beyond) if up else m[q]/(1-beyond)
            cc.append(bool(np.nanmin(v)<=L) if up else bool(np.nanmax(v)>=L))
        if cc: out.append((day,e["label"],up,beyond*100,back,float(np.mean(cc))))
print("days",len({o[0] for o in out}),"events",len(out),"secs",round(time.time()-T0))
def dayboot(d,v):
    D=collections.defaultdict(list)
    for a,b in zip(d,v): D[a].append(b)
    x=np.array([np.mean(q) for q in D.values()]); b=x[rng.integers(0,len(x),(8000,len(x)))].mean(1)
    return x.mean(),np.quantile(b,.025),np.quantile(b,.975),len(x),(x<0).sum()
d=[o[0] for o in out]
print("came back %", [round(100*x,1) for x in dayboot(d,[o[4] for o in out])[:3]],"control",[round(100*x,1) for x in dayboot(d,[o[5] for o in out])[:3]],"diff",[round(100*x,1) for x in dayboot(d,[o[4]-o[5] for o in out])[:3]],"median beyond",round(float(np.median([o[3] for o in out])),2))
d=[o[0] for o in low]
for nm,i in(("mid +600 s",3),("control same contract",4),("last from the event print",5)):
    print("day low",nm,len(low),"events",[round(float(x),2) for x in dayboot(d,[o[i] for o in low])])
print("diff",[round(float(x),2) for x in dayboot(d,[o[3]-o[4] for o in low])])
json.dump([out,low],open("a2.json","w"))
