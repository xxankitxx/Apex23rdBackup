"""Agent 03. The day-redrawn range of 'final result minus mark' for red whole-quantity readings at every checkpoint of the document."""
from core import *
S=[t for t in load(lambda m:m['acct']) if t.screen]
for h in(5,15,30,60,120,300,600):
    x=[(t.day,t.net-v) for t in S for v in [at(t,h,True)] if v is not None and v<0]; k=sorted({d for d,_ in x}); s=np.array([sum(v for d,v in x if d==e) for e in k])
    r=np.random.default_rng(7).integers(0,len(k),(20000,len(k))); z=np.percentile(s[r].sum(1),[2.5,97.5]).round(0); print(h,'s trades',len(x),'days',len(k),'sum',round(sum(v for _,v in x)),'95 %',z,'includes zero',bool(z[0]<0<z[1]))
