import sys; sys.path[:0]=['D:/ApexOptions/research/sweet50','D:/ApexOptions/research/sweet50/agent_learn']
import bench as B, numpy as np
P=B.load(); PA=("apex_edge","spot_orb45"); G={d:[r for r in P["data"][d]["rows"] if r[1] in PA and r[0]<=21600] for d in P["days"]}
for d in G: G[d].sort(key=lambda r:(r[0],r[1]!="apex_edge"))
def go(q,R):
    o={}
    for d,rs in G.items():
        f=-1;m=[]
        for r in rs:
            if r[0]<=f or R.random()<q: continue
            m.append(B.My(r[1],r[2],"own",r[0],int(r[4][0]),float(r[3][0]))); f=int(r[4][0])
        o[d]=m
    return B.stat(o)
print(go(0,np.random.default_rng(0))["score"])
for q in (.1,.2,.3,.4):
    S=[go(q,np.random.default_rng(k)) for k in range(2000)]; a=np.array([s["score"] for s in S]); print(q,"mean %.2f sd %.2f"%(a.mean(),a.std()),"5/50/95/99 %",np.percentile(a,[5,50,95,99]).round(2),"lost days",np.mean([s["dlost"] for s in S]))
