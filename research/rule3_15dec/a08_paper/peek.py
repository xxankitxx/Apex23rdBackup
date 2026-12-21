import os,sys,collections
sys.path.insert(0, r"D:\ApexOptions\research\rule3_15dec")
import r3kit as R
d=R.K.DAYS[20]
allb,_=R.L.books_for(d,None)
print(len(allb)); names=sorted(allb)
fams=collections.defaultdict(list)
for n in names: fams[R.fam(n)].append(n)
for f,v in fams.items(): print(f,len(v),v[:40])
b=allb["ts_c20_9y"]["trades"]; print(b[0]); print(len(b))
print({k:R.fam(k) for k in ("ts_c20_9y","spot_orb45","apex_edge","noise_brk")})
tot=0;noexit=0
for dd in R.K.DAYS:
    a,_=R.L.books_for(dd,None)
    for n,v in a.items():
        for t in v["trades"]:
            tot+=1
            if t.get("t_out") is None or t.get("exit") is None: noexit+=1
print(tot,noexit)
