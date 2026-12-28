"""Where the document's -0.07 % and -0.26 % come from: the print of the break against the middle of bid and ask; breaks up and down apart; middle to middle."""
from hdr import *
import pickle
rows=pickle.load(open(W+'b1_rows.pkl','rb')); D=strike_days(); r0=np.random.default_rng(1); K=r0.integers(0,40,(2000,40))
def med(day,v):
    v=np.array(v); day=np.array(day); G=[v[day==i] for i in range(40)]; b=[np.median(np.concatenate([G[j] for j in k])) for k in K[:400]]; return '%+.3f (%+.3f to %+.3f)'%(np.median(v),*np.percentile(b,[2.5,97.5]))
for h,n in ((2,60),(3,180)):
    x=[r for r in rows if r[7][0] is not None and r[7][h] is not None]
    for nm,s in (('all',x),('UP',[r for r in x if r[5]=='UP']),('DOWN',[r for r in x if r[5]=='DOWN'])):
        d=[D.index(r[0]) for r in s]; g=[1 if r[5]=='UP' else -1 for r in s]; q0=[r[7][0][1] for r in s]; q=[r[7][h][1] for r in s]
        mm=[a*100*((1+a*y/100)/(1+a*z/100)-1) for a,y,z in zip(g,q,q0)]
        print(n,'s',nm,len(s),'| middle of the quote at the break against the print',med(d,q0),'| after',n,'s against the print',med(d,q),'| middle to middle',med(d,mm),'mean','%+.3f'%np.mean(mm),'| further than at the break, middle to middle %.1f %%'%(100*np.mean(np.array(mm)>0)),'against the print %.1f %%'%(100*np.mean(np.array(q)>0)),'beyond the line %.1f %%'%(100*np.mean([r[7][h][0]>0 for r in s])))
