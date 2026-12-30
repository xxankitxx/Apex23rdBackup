import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50")
import bench as B, numpy as np
P=B.load(); D=P["days"]; print(len(D),D[0],D[-1]); 
for d in D: 
    x=P["data"][d]; print(d,x["facts"],len(x["rows"]),"books",len(x["sum"]), "won%",round(100*np.mean([r[3][0]>0 for r in x["rows"]])))
bs=sorted({b for d in D for b in P["data"][d]["sum"]})
o=[]
for b in bs:
    A=[P["data"][d]["sum"].get(b,[]) for d in D]; a=[r for x in A for r in x]; ds=[sum(x) for x in A if x]
    h1=sum(sum(x) for x in A[:15]);h2=sum(sum(x) for x in A[15:])
    o.append((np.mean([x>0 for x in ds]),b,len(ds),len(a),np.mean(a),np.mean([r>0 for r in a]),np.median(ds),min(ds),h1,h2))
for x in sorted(o,reverse=True): print(f"{x[1]:22} dayswon {x[0]:.2f} of {x[2]:2} n {x[3]:4} avg {x[4]:+.1f} win {x[5]:.2f} med {x[6]:+.1f} min {x[7]:+.0f} halves {x[8]:+.0f} {x[9]:+.0f}")
