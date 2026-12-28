"""Can one curve serve everything? October and November only, one day left out at a time. And: promised against seen after slow, normal and fast half-hours."""
from f0 import *
import pickle
R=pickle.load(open("f1.pkl","rb")); K=("opt","idx")
def curve(x): x=np.sort(x); n=len(x); return lambda r: 1-np.searchsorted(x,r,side="left")/n
def pack(kind,h,w):
    u,dn,mm,day,pp,ss,Q,yu,yd,ok=R[kind,h]; return dict(u=u,dn=dn,rec=mm[:,2],day=day,ss=ss,Q=Q,yu=yu,yd=yd,f=math.sqrt(HM[h]))
P={(k,h):pack(k,h,1) for k in K for h in range(4)}; D=sorted(set(P["opt",0]["day"]))
def run(w,scope):
    out={}
    pred={k:(np.zeros(v["Q"].shape),np.zeros(v["Q"].shape)) for k,v in P.items()}
    for d in D:
        us={k:np.concatenate([P[k,h]["rec"][P[k,h]["day"]!=d] for h in range(4)]).mean() for k in K}
        X={}
        for key,v in P.items():
            tr=v["day"]!=d; m=(w*v["rec"]+(1-w)*us[key[0]])*v["f"]; X[key]=np.r_[v["u"][tr]/m[tr],v["dn"][tr]/m[tr]]
        for key,v in P.items():
            te=v["day"]==d; m=(w*v["rec"]+(1-w)*us[key[0]])*v["f"]
            src=[key] if scope=="own" else [(key[0],h) for h in range(4)] if scope=="kind" else list(P)
            # each window and kind weighs the same in a shared curve
            cs=[curve(X[s]) for s in src]; r=v["Q"][te]/m[te][:,None]; p=np.mean([c(r) for c in cs],0); pred[key][0][te]=p; pred[key][1][te]=p
    return pred
for w in (1,.5):
    base=None
    for scope in ("own","kind","all"):
        p=run(w,scope); e=[np.mean([(p[k][0]-P[k]["yu"])**2,(p[k][1]-P[k]["yd"])**2]) for k in P]
        if base is None: base=e
        print("recent share",w,"curve:",{"own":"one per window and instrument","kind":"one per instrument","all":"one for everything"}[scope]," ".join("%.5f"%x for x in e),"| loss against own %:"," ".join("%+.2f"%(100*(x/y-1)) for x,y in zip(e,base)))
        if scope in ("own","all"):
            for k in K:
                rows=[]
                for h in range(4):
                    v=P[k,h]; q=np.quantile(v["rec"],[1/3,2/3]); g=np.digitize(v["rec"],q); pr=(p[k,h][0]+p[k,h][1])/2; y=(v["yu"]+v["yd"])/2; mid=slice(2,6)
                    rows.append(" ".join("%.0f/%.0f"%(100*pr[g==i][:,mid].mean(),100*y[g==i][:,mid].mean()) for i in range(3)))
                print("    ",k,"promised/seen after a slow, normal, fast half-hour, middle distances:"," | ".join(rows))
                rows=[]
                for h in range(4):
                    v=P[k,h]; g=np.digitize(v["ss"],[2700,9900]); pr=(p[k,h][0]+p[k,h][1])/2; y=(v["yu"]+v["yd"])/2; rows.append(" ".join("%.0f/%.0f"%(100*pr[g==i][:,2:6].mean(),100*y[g==i][:,2:6].mean()) for i in range(3)))
                print("    ",k,"promised/seen 09:20-10:00, 10:00-12:00, 12:00-14:50:"," | ".join(rows))
print("average minute change, option %.2f, NIFTY %.2f points"%(np.mean([P["opt",h]["rec"].mean() for h in range(4)])*.7979,np.mean([P["idx",h]["rec"].mean() for h in range(4)])*.7979))
