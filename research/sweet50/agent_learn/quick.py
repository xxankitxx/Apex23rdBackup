"""the same walk as bench.run, but every list is made only when a rule asks for it (research speed only; final figures come from bench.py)"""
import sys,time; sys.path[:0]=['D:/ApexOptions/research/sweet50','D:/ApexOptions/research/sweet50/agent_learn']
import bench as B, numpy as np
from bisect import bisect_right as br
class Z:
    def __getattr__(s,k):                                   # only called when missing
        D,t=s.D,s.t
        if k=="sigs": v=[B.Sig(r[1],r[2],dict(r[5])) for r in s.g]
        elif k=="done": v=D["fin"][:br(D["os"],t)]
        elif k=="live": v=[D["ops"][q] for q in range(br(D["is"],t-1)) if D["ends"][q]>t]
        elif k=="recent": v=D["ops"][br(D["is"],t-901):br(D["is"],t-1)]
        elif k=="mine": v=list(s.m)
        elif k in("spot","straddle"): v=D[k][:t//60].copy()
        else: raise AttributeError(k)
        s.__dict__[k]=v; return v
def run(make):
    P=B.load(); pol=make(); out={}; past=[]
    for d in P["days"]:
        D=P["data"][d]; free=-1; mine=[]; cap=1.
        for t,g in D["groups"]:
            if t<=free or t>21600: continue
            s=Z(); s.D,s.g,s.m=D,g,mine[:]; s.day,s.t,s.min=d,t,t//60; s.facts=dict(D["facts"]); s.pnl=100*(cap-1); s.past=past
            a=pol(s)
            if a is None: continue
            r=g[a[0]]; e=B.EI[a[1]]; x=float(r[3][e]); free=int(r[4][e]); mine.append(B.My(r[1],r[2],a[1],t,free,x)); cap*=1+x/100
        out[d]=mine; past=past+[(d,dict(D["facts"]),D["sum"])]
    return out
def one(a):
    f,i=a; t=time.time()
    try: r=run(B.mechs(f)[i]["make"])
    except Exception as e:
        import traceback; r=traceback.format_exc()[-500:]
    return i,r,time.time()-t
if __name__=="__main__":
    from multiprocessing import Pool
    f=B.HERE+"agent_learn/"+sys.argv[1]; Ms=B.mechs(f); w=set(sys.argv[2:]); I=[i for i,m in enumerate(Ms) if not w or m["name"] in w]; D=B.load()["days"]
    with Pool(2) as p:
        R=[]
        for i,r,t in p.imap_unordered(one,[(f,i) for i in I]):
            if isinstance(r,str): print(Ms[i]["name"],"ERROR",r); continue
            print(Ms[i]["name"],"%.2f %.0fs"%(B.stat(r)["score"],t),flush=True) if t>25 else 0; R.append((B.stat(r)["score"],B.line(Ms[i]["name"],B.stat(r))[:200].replace(" "*22,"")+" | %+.2f %+.2f | %.0fs"%(B.stat(r,D[:15])["score"],B.stat(r,D[15:])["score"],t)))
        for _,l in sorted(R,reverse=True): print(l)
