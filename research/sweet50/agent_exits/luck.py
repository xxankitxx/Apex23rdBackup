from fast import *; import mech
r=frun(next(m for m in mech.MECHS if m["name"]=="COMBO climb out, then protect")["make"],mech.PAIR); from collections import Counter
L=[x.exit for v in r.values() for x in v]; print(Counter(L)); S=[]
for z in range(200):
    q=np.random.default_rng(z)
    def mk():
        def p(s):
            for b in mech.PAIR:
                for k,x in enumerate(s.sigs):
                    if x.book==b: return k,str(q.choice(L))
        return p
    a=B.stat(frun(mk,mech.PAIR)); S.append((a['score'],a['dlost'],a['lost']))
S=np.array(S); print(np.percentile(S,[5,50,95,100],axis=0), (S[:,0]>=2.89).sum())
