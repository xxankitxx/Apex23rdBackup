import sys; H="D:/ApexOptions/research/sweet50/"; sys.path[:0]=[H,H+"agent_brakes"]
import bench as B, numpy as np
from kit import *
for nm,P in (("pair",PAIR),("trio",PAIR+(LEAD,)),("trio9s",PAIR+("c20_9s",))):
    Z=[]
    def ok(a,x,Z=Z):
        Z.append((a.s.day,a.s.t,a.n,a.pnl,a.ls,a.ws,a.since,a.last and a.last.rr==x.rr,a.friends(x.rr,(x.book,)),a.foes(x.rr),x.book,x.f,sgn(x.rr)*a.back(15),a.last and a.last.r>0)); return True
    R=B.run(G(ok,P)); r=[m.r for d in R for m in R[d]]; print(nm,len(Z),len(r)); r=np.array(r)
    def sh(n,f):
        g={}
        for z,v in zip(Z,r): g.setdefault(f(z),[]).append(v)
        print(f"  {n}:"," | ".join(f"{k}: {len(v)} won {np.mean(np.array(v)>0)*100:.0f}% avg {np.mean(v):+.1f}" for k,v in sorted(g.items(),key=lambda q:str(q[0]))))
    sh("book",lambda z:z[10]); sh("nth",lambda z:min(z[2],5)); sh("pnl",lambda z:int(np.digitize(z[3],[-10,-.01,.01,10,20,30]))); sh("lstreak",lambda z:z[4]); sh("wstreak",lambda z:z[5])
    sh("since",lambda z:(z[13],int(np.digitize(z[6],[5,15,30,60,120])))); sh("sameside",lambda z:(z[13],z[7])); sh("hour",lambda z:z[1]//3600); sh("friends",lambda z:min(z[8]//5,8)); sh("foes",lambda z:min(z[9]//5,8)); sh("net",lambda z:int(np.sign(z[8]-z[9])))
    sh("agree",lambda z:None if z[11]["agree_same"] is None else min(int(z[11]["agree_same"]),6)); sh("mv15",lambda z:int(np.digitize(z[12],[-20,0,20,40])))
