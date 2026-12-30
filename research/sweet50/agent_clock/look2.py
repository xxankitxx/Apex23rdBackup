import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50"); import bench as b, numpy as np
P=b.load(); T=[]
for i,d in enumerate(P["days"]):
    D=P["data"][d]
    for r in D["rows"]: T.append((i,r[1],r[0]/60,r[2],r[3],D["facts"],D["groups"]))
F={"pull":["apex_edge"],"orb":["spot_orb45"],"lead":["pgb_c20_9y"],"9v":["c20_9v"],"9t":["c20_9t"],"fxc":["fx_c20_9y"],"tt8":["t28_tt8"],"core":["t28_core"],"pb45":["spot_pb45"],"sq":["sq_expand"],"noise":["noise_brk"],"ftp":["spot_ft_prem10"],"orbf":["orbfade"],"chb":["ch_break"],"p02c":["p02_clock"],"adv":["adv_expand"]}
B=[0,15,30,45,75,105,150,195,240,285,330,362]
E=[0,1,2,4,8,13,14,16,21]
def row(n,X):
    if len(X)<4: return
    a=np.array([x[4] for x in X]); h=np.array([x[0]<15 for x in X])
    g=lambda q:"%+.1f/%2.0f"%(q.mean(),100*(q>0).mean()) if len(q) else "-"
    print(f"{n:16} n{len(X):4} h1 {g(a[h,0]):8} h2 {g(a[~h,0]):8} |"," ".join(f"{b.EXITS[e][:12]}:{g(a[:,e])}" for e in E))
for f,k in F.items():
    X=[x for x in T if x[1] in k]; row(f,X)
    for lo,hi in zip(B,B[1:]): row(f" {f} {lo}-{hi}",[x for x in X if lo<=x[2]<hi])
    for w,t in (("eve",lambda q:q["eve"]),("expiry",lambda q:q["expiry"]),("wed",lambda q:q["weekday"]==2),("thu",lambda q:q["weekday"]==3),("fri",lambda q:q["weekday"]==4),("gap>75",lambda q:abs(q["gap"] or 0)>75),("gap<75",lambda q:abs(q["gap"] or 0)<=75)): row(f" {f} {w}",[x for x in X if t(x[5])])
    row(f" {f} with gap",[x for x in X if (x[5]["gap"] or 0)*(1 if x[3]=="CE" else -1)>0]); row(f" {f} against",[x for x in X if (x[5]["gap"] or 0)*(1 if x[3]=="CE" else -1)<0])
