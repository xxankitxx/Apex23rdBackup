# The fixed list of 51 comparisons. stats16.py <folder> <name> <half: 1|2|all>
from lib16 import *
import sys,glob,json
DR=4000
def tables(S,name):
    fs=sorted(glob.glob(f"{S}/{name}_*.npz"),key=lambda f:int(f.rsplit("_",1)[1][:-4])); Z=[np.load(f) for f in fs]
    return tuple((np.concatenate([z[a] for z in Z]),list(Z[0][b])) for a,b in (("A","col"),("M","mcol"),("P","pcol")))+([str(d) for d in Z[0]["days"]],)
class T:
    def __init__(s,S,name,half):
        (A,C),(M,MC),(P,PC),D=tables(S,name); nd=len(D); mid=20+(nd-20)//2; lo,hi={"1":(20,mid),"2":(mid,nd),"all":(20,nd)}.get(half) or tuple(map(int,half.split("-"))); s.span=(D[lo],D[hi-1],hi-lo)
        cut=lambda Q,q:{c:Q[(Q[:,0]>=lo)&(Q[:,0]<hi)][:,j].astype(float) for j,c in enumerate(q)}
        s.a=a=cut(A,C); s.M=cut(M,MC); s.P=cut(P,PC); s.lo=lo; s.n=hi-lo; s.W=np.random.default_rng(195).multinomial(s.n,np.ones(s.n)/s.n,size=DR).astype("f4")   # whole days drawn again
        a["y"]=np.where((a["out"]==2)|(a["inside"]==1),np.nan,a["out"]); a["coin"]=np.where(np.isfinite(a["y"]),np.clip(.5+a["side"]*(a["c0"]-a["X"])/(2*a["U"]),0,1),np.nan); a["ex_"]=a["y"]-a["coin"]
        a["size"]=np.abs(a["m30"])/a["U"]; s.nm=a["named"]==1; s.grid=a["named"]==0; s.od=s.grid&(a["ex"]==0)
        s.st=(np.digitize(a["k"],[45,135,255])*9+np.digitize(a["pace"],[.38,.55])*3+np.digitize(a["app10"]/a["U"],[1,2])).astype(int)
        s.st2=(np.digitize(a["k"],[45,135,255])*9+np.digitize(a["pace"],[.28,.34,.40,.46,.53,.62,.75,.95])).astype(int)   # for the size of a move: finer groups of pace
    def grid2(s,m,v,st,K): x=(s.a["day"][m]-s.lo).astype(int)*K+st[m]; return np.bincount(x,v[m],s.n*K).reshape(s.n,K),np.bincount(x,minlength=s.n*K).reshape(s.n,K).astype(float)
    def diff(s,m1,m2,v,st=None):                                             # mean of v in m1 minus m2, equal groups, weights of m1
        v=s.a[v] if isinstance(v,str) else v; f=np.isfinite(v); m1,m2=m1&f,m2&f; K=36; st=s.st if st is None else st; a1,n1=s.grid2(m1,v,st,K); a2,n2=s.grid2(m2,v,st,K); g=(n1.sum(0)>=20)&(n2.sum(0)>=20); out=dict(n1=int(m1.sum()),n2=int(m2.sum()),lev=float(v[m1].mean()) if m1.any() else np.nan,ord=float(v[m2].mean()) if m2.any() else np.nan)
        if not g.any(): return dict(out,est=np.nan,lo=np.nan,hi=np.nan,se=np.nan,z=np.nan,used=0)
        a1,n1,a2,n2=a1[:,g],n1[:,g],a2[:,g],n2[:,g]; w=n1.sum(0)/n1.sum(); e=float(((a1.sum(0)/n1.sum(0)-a2.sum(0)/n2.sum(0))*w).sum())
        q=((s.W@a1)/np.maximum(s.W@n1,1e-9)-(s.W@a2)/np.maximum(s.W@n2,1e-9))@w; return dict(out,est=e,lo=float(np.percentile(q,2.5)),hi=float(np.percentile(q,97.5)),se=float(q.std()),z=float(e/q.std()),used=float(n1.sum()/m1.sum()))
    def slope(s,m,x,v):                                              # how much v rises when x goes from 0 to 1, equal groups
        v=s.a[v] if isinstance(v,str) else v; m=m&np.isfinite(v)&np.isfinite(x); st=s.st[m]; c=np.maximum(np.bincount(st,minlength=36),1); X=x[m]-(np.bincount(st,x[m],36)/c)[st]; Y=v[m]-(np.bincount(st,v[m],36)/c)[st]; d=(s.a["day"][m]-s.lo).astype(int)
        a,b=np.bincount(d,X*Y,s.n),np.bincount(d,X*X,s.n); e=a.sum()/b.sum(); q=(s.W@a)/(s.W@b); return dict(n1=int(m.sum()),est=float(e),lo=float(np.percentile(q,2.5)),hi=float(np.percentile(q,97.5)),se=float(q.std()),z=float(e/q.std()),sdx=float(X.std()))
    def mean(s,m,v): v=s.a[v] if isinstance(v,str) else v; m=m&np.isfinite(v); d=(s.a["day"][m]-s.lo).astype(int); a,b=np.bincount(d,v[m],s.n),np.bincount(d,minlength=s.n); q=(s.W@a)/np.maximum(s.W@b.astype("f4"),1e-9); return dict(n=int(m.sum()),est=float(a.sum()/max(b.sum(),1)),se=float(q.std()),lo=float(np.percentile(q,2.5)),hi=float(np.percentile(q,97.5)))
def kinds(t):
    k=t.a["kind"].astype(int); return [("all levels",t.nm)]+[(nm,t.nm&((k&b)>0)&((t.a["orig"]==1) if b==SWG else True)) for b,nm in KIND.items()]
def rg(r,f=1): return f"{f*r['est']:+6.2f} ({f*r['lo']:+.2f} to {f*r['hi']:+.2f}) z {r['z']:+5.2f}"
if __name__=="__main__":
    t=T(sys.argv[1],sys.argv[2],sys.argv[3]); a=t.a; R={}; ex="ex_"; quiet=len(sys.argv)>4
    print("==",sys.argv[2],t.span,"levels",int(t.nm.sum()),"ordinary",int(t.od.sum()),"| over inside the first minute",round(100*a["inside"][t.nm].mean(),1),"%, open",round(100*(a["out"][t.nm]==2).mean(),2),"%")
    def put(key,r,txt): R[key]=r; print("  ",txt)
    for v,f,txt in ((ex,100,"1 held first, in 100: level / coin from the same place, then the excess against ordinary prices' excess"),("m10",1,"2 next 10 minutes, points toward the bounce"),("m30",1,"3 next 30 minutes"),("size",1,"4 size of the 30-minute move, in normal five-minute moves")):
        print(txt)
        for nm,m in kinds(t):
            r=t.diff(m,t.od,v,t.st2 if v=="size" else None); extra=""
            if v==ex: q=m&np.isfinite(a["y"]); o=t.od&np.isfinite(a["y"]); r.update(held=float(a["y"][q].mean()),coin=float(a["coin"][q].mean()),oheld=float(a["y"][o].mean()),ocoin=float(a["coin"][o].mean())); extra=f"held {100*r['held']:5.1f} coin {100*r['coin']:5.1f} | ordinary {100*r['oheld']:5.1f} coin {100*r['ocoin']:5.1f} | "
            put(f"{v}|{nm}",r,f"{nm:27s} n {r['n1']:6d}/{r['n2']:5d} {extra}{f*r['lev']:+6.2f} against {f*r['ord']:+6.2f} | difference {rg(r,f)}")
    M=t.M; L=M["named"]==1; bin_=np.digitize(M["move"],[-1,-1/3,1/3,1]); print("second control: same distance, same moment"); day=(M["day"]-t.lo).astype(int)
    def strat(v,ok):                                                  # equal movement in the ten minutes before
        e=np.zeros(DR); tot=0; n=0; f=lambda q,w=None:np.bincount(day[q],w,t.n).astype("f4")
        for b in range(5):
            x,y=ok&L&(bin_==b)&np.isfinite(v),ok&~L&(bin_==b)&np.isfinite(v)
            if x.sum()<20 or y.sum()<20: continue
            w=x.sum(); tot+=w*(v[x].mean()-v[y].mean()); n+=w; e+=w*((t.W@f(x,v[x]))/np.maximum(t.W@f(x),1e-9)-(t.W@f(y,v[y]))/np.maximum(t.W@f(y),1e-9))
        e/=n; return dict(n1=int(n),est=float(tot/n),lo=float(np.percentile(e,2.5)),hi=float(np.percentile(e,97.5)),se=float(e.std()),z=float(tot/n/e.std()),lev=float(v[ok&L&np.isfinite(v)].mean()),ord=float(v[ok&~L&np.isfinite(v)].mean()))
    rc=(M["k"]>=0).astype(float); yy=np.where(M["out"]==2,np.nan,M["out"]); al=np.ones(len(rc),bool)
    for nm,v,ok,f in (("reached within 30 minutes, in 100",rc,al,100),("then back off first, in 100",yy,rc>0,100),("then the next 30 minutes, points",M["m30"],rc>0,1)): r=strat(v,ok); put("second|"+nm,r,f"{nm:34s} pairs {r['n1']:6d} level {f*r['lev']:+6.1f} ordinary {f*r['ord']:+6.1f} | difference {rg(r,f)}")
    print("the score's design (excess over the coin, in 100)"); N,H,F=t.nm,a["Hd"],a["Fd"]; never=N&(H==0)&(F==0)&~np.isfinite(a["ageT"]); K=[("held once",1,1),("held twice",2,2),("held 3 times or more",3,99)]
    f=np.isfinite(a["y"]); say=lambda m:f"held {100*a['y'][m&f].mean():5.1f} coin {100*a['coin'][m&f].mean():5.1f}"
    print("   never tested today:",say(never),"n",int((never&f).sum()),"| never tested ordinary:",say(t.grid&(H==0)&(F==0)))
    for nm,p,q in K: m=N&(H>=p)&(H<=q)&(F==0); r=t.diff(m,never,ex); put("rec|"+nm+" against never tested",r,f"{nm:22s} against never tested levels   n {r['n1']:6d}/{r['n2']:6d} {say(m)} | {rg(r,100)}")
    for nm,p,q in K: g=(H>=p)&(H<=q)&(F==0); r=t.diff(N&g,t.grid&g,ex); put("rec|"+nm+" against ordinary, same record",r,f"{nm:22s} against ordinary, same record  n {r['n1']:6d}/{r['n2']:6d} ordinary {say(t.grid&g)} | {rg(r,100)}")
    m=N&(H>=1)&(F>=1); r=t.diff(m,N&(H>=1)&(F==0),ex); put("rec|broken before",r,f"held before AND broken before, against held and never broken  n {r['n1']:6d}/{r['n2']:6d} {say(m)} | {rg(r,100)}")
    te=N&(H>=1); D=1-.5**(a["H"]+a["F"]+.5*a["T"]); s45=N&np.isfinite(a["S"])
    for nm,x,m in (("age of the last hold (fresh against forgotten)",np.exp(-a["ageH"]/TAU),te),("size of the last bounces (0 to full marks)",np.minimum(a["travel"]/6,1),s45),("speed of the last bounces (0 to full marks)",1/(1+a["delay"]/45),s45),("strength (0 to 100)",a["S"]/100,s45),("depth (0 to 100 %)",D,s45)): r=t.slope(m,x,ex); put("rec|"+nm,r,f"{nm:46s} n {r['n1']:6d} | {rg(r,100)}")
    g=a["flip"]==1; r=t.diff(N&g,t.grid&g,ex); put("rec|broken, then visited from the other side",r,f"broken, then visited from the other side, against ordinary n {r['n1']:6d}/{r['n2']:6d} {say(N&g)} | {rg(r,100)}")
    nb=np.array([bin(int(q)).count("1") for q in a["kind"]]); r=t.diff(N&(nb>=2),N&(nb==1),ex); put("rec|two kinds at one price",r,f"two or more kinds at one price, against one kind n {r['n1']:6d}/{r['n2']:6d} {say(N&(nb>=2))} | {rg(r,100)}")
    P=t.P; z=lambda q:np.nan_to_num(P[q]); bal=.045*(z("Ds")*z("Ss")-z("Dr")*z("Sr")); d=(P["day"]-t.lo).astype(int); print("the points themselves (futures part, of 4.5 each way): middle size",round(float(np.median(abs(bal))),2),"90th",round(float(np.percentile(abs(bal),90)),2),"n",len(bal))
    for q in ("n10","n30"):
        x,y=bal-bal.mean(),P[q]/P["U"]; aa,b=np.bincount(d,x*y,t.n),np.bincount(d,x*x,t.n); e=aa.sum()/b.sum(); qq=(t.W@aa)/(t.W@b); top=abs(bal)>=1; ok=top&(P[q]!=0); r=dict(n1=int(len(x)),est=float(e),lo=float(np.percentile(qq,2.5)),hi=float(np.percentile(qq,97.5)),se=float(qq.std()),z=float(e/qq.std()),right=float((np.sign(bal[ok])==np.sign(P[q][ok])).mean()),pts=float((np.sign(bal[ok])*P[q][ok]).mean()),ntop=int(ok.sum()))
        put("points|"+q,r,f"next {q[1:]} minutes, U per point {rg(r)} | 1 point or more: {r['ntop']} looks, right {100*r['right']:.1f} %, NIFTY went {r['pts']:+.2f} points that way")
    print("beyond 1.96:",sum(abs(r['z'])>1.96 for r in R.values()),"beyond 3.29:",sum(abs(r['z'])>3.29 for r in R.values()),"of",len(R)); json.dump({"span":t.span,"R":R},open(f"{sys.argv[1]}/{sys.argv[2]}_{sys.argv[3]}.json","w"))
