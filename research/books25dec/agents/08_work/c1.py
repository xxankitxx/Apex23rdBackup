import pickle,numpy as np; from rules import *; from b1 import run,st
H=pickle.load(open('hist.pkl','rb')); L=[]
for d,v in sorted(H.items()):
    if not isinstance(v,list): continue
    for x in v:
        b=x['b'].astype(float).copy(); n=x['n']
        if n+1>len(b): continue
        b[n]=x['ret']; sp=x['sp'].astype(float)      # the study's own exit price stays
        L.append((d,x["k"],b-.21,sp,np.ones(len(b)),None,n))     # .21+.30 = the 0.51 % cost of that bench
bad=[d for d,v in H.items() if isinstance(v,str)]; print('skipped days',len(bad))
g=[x for x in L if np.nanmax(x[2][:x[6]+1])>=5]; print('trades',len(L),'days',len({x[0] for x in L}),'lost',sum(x[2][x[6]]-.3<=0 for x in L),'mean %+.2f'%np.mean([x[2][x[6]]-.3 for x in L]),'| up5',len(g),'of them lost',sum(x[2][x[6]]-.3<=0 for x in g),'| up10',sum(np.nanmax(x[2][:x[6]+1])>=10 for x in g),'lost',sum(x[2][x[6]]-.3<=0 for x in g if np.nanmax(x[2][:x[6]+1])>=10))
ds=sorted({x[0] for x in L}); odd,even=set(ds[::2]),set(ds[1::2]); h1,h2=set(ds[:len(ds)//2]),set(ds[len(ds)//2:])
pickle.dump(L,open("histL.pkl","wb"))
for rn,(fn,vs) in list(RULES.items())[:3]:
    for v in vs:
        o=run(L,fn,v); s=st(o); print(f"{rn:18}{v:4} sold early {s['ch']:3} on {s['chd']:3}d better {s['bett']:3} | losers saved {s['saved']:3} winners lost {s['lost']:3} winners cut {s['cutw']:3} | lost {s['lb']}->{s['la']} | gain {s['gain']:+7.0f} (odd {st(o,odd)['gain']:+.0f} even {st(o,even)['gain']:+.0f} first half {st(o,h1)['gain']:+.0f} second {st(o,h2)['gain']:+.0f}) mean {s['base']:+.2f}->{s['mean']:+.2f} | same waits at random {s['rm']:+.0f}, rule better in {s['p']:.2f}")
