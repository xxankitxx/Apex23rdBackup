"""If results had no memory at all: draw trades at random from the recorded ones and play the same rules. How much of the gain is arithmetic?"""
import sys; H="D:/ApexOptions/research/sweet50/"; sys.path[:0]=[H]
import bench as B, numpy as np
P=B.load(); rg=np.random.default_rng(1)
E=B.EI
rows=[r for d in P["days"] for r in P["data"][d]["rows"]]
pr=np.array([[r[3][0],r[3][E["sell +15"]]] for r in rows if r[1] in("apex_edge","spot_orb45")],float); ld=np.array([[r[3][0],r[3][E["sell +15"]]] for r in rows if r[1]=="c20_9s"],float)
R=B.run(B.pair); cnt=[len(m) for m in R.values()]
def sim(rule,N=4000):
    Z=[]
    for _ in range(N):
        s=0;L=0
        for n in rg.choice(cnt,30):
            c=1.;slots=[0]*n+[1]*4; rg.shuffle(slots)
            for k in slots:
                p=100*(c-1)
                if rule=="pair":
                    if k: continue
                    c*=1+pr[rg.integers(len(pr))][0]/100; continue
                if p>=20 or(k and p>=0) or(k and rule=="nohelp"): continue
                q=(ld if k else pr); c*=1+q[rg.integers(len(q))][1 if p<0 else 0]/100
            D=c-1; s+=min(D,.3)-.05*(D<0); L+=D<0
        Z.append((s,L))
    Z=np.array(Z); return f"{rule}: score mean {Z[:,0].mean():+.2f} 5-95% {np.percentile(Z[:,0],5):+.2f}..{np.percentile(Z[:,0],95):+.2f}; losing days mean {Z[:,1].mean():.1f}"
for r in("pair","nohelp","full"): print(sim(r,1000))
