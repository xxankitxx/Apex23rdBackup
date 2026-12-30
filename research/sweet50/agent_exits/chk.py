from fast import *; import mech
bk=mech.PAIR
Rs=[]
for m in mech.MECHS:
    b=bk+(("ch_break",) if "breakout book rides" in m["name"] else ("m2.0_s0.6",) if "third book" in m["name"] else ())
    r=frun(m["make"],b); Rs.append((B.stat(r),m["name"],r))
for a,n,r in sorted(Rs,key=lambda q:-q[0]['score']): print(B.line(n,a),"| %+.2f %+.2f"%(B.stat(r,H)['score'],B.stat(r,Z)['score']))
def D(r): return {d:100*(np.prod([1+x.r/100 for x in v])-1) for d,v in r.items()}
b0=D(frun(lambda:B.pair()(None) if 0 else B.pair(),bk))
for k in("COMBO climb out, then protect","COMBO climb out, protect, expiry waits"):
    r=D(next(q[2] for q in Rs if q[1]==k)); print(k,[(d[5:],round(b0[d]),round(r[d])) for d in r if abs(b0[d]-r[d])>.5])
