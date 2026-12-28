
from sim import *; import time
for w,B in(('C',[b for b in BOOKS if not b.startswith('spot_orb45')]),('R',[b for b in BOOKS if b!='orb_right'])):
    k,c=prune(B,L.L30); print(w,len(B),len(k),k); print(c)
E=events(k,L.L30); n=len(k); P=combos(n,3); mem=members(P,n); t=time.time(); M=matrix(E,mem,len(P)); print('triples',len(P),time.time()-t, 'events',sum(len(d) for b in E for d in b))
bad=0
for r in range(0,len(M),max(1,len(M)//300)): bad=max(bad,abs(L.acct([k[i] for i in P[r]])['days'].values-M[r]).max())
print('max diff vs L.acct',bad)
