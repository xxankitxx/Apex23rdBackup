import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50")
import bench as B, numpy as np
P=B.load(); R=B.run(B.pair)
for i,(d,m) in enumerate(R.items()):
    f=P["data"][d]["facts"]; D=100*(np.prod([1+x.r/100 for x in m])-1)
    print(i,f["expiry"],f["eve"],f"{D:+6.1f} |"," ".join(f"{x.i//60}{'P' if x.book=='apex_edge' else 'O'}{x.rr[0]}{x.r:+.0f}" for x in m))
def fx(e,bk=("apex_edge","spot_orb45")):
    def mk(s):
        for b in bk:
            for k,x in enumerate(s.sigs):
                if x.book==b: return k,e
    return mk
for e in B.EXITS: print(B.line(e,B.stat(B.run(lambda e=e:fx(e)))))
import collections
c=collections.defaultdict(list)
for d in P["days"]:
    for r in P["data"][d]["rows"]: c[r[1]].append(float(r[3][0]))
print(len(c)); 
for b,v in sorted(c.items(),key=lambda z:-len(z[1])): print(b,len(v),f"{np.mean(v):+.1f}",f"{np.mean(np.array(v)>0)*100:.0f}",end=" ; ")
