"""Agent 26 on agent 20: support lost, on the 471 earlier sessions, using only prices really printed at the end of a minute (no line drawn inside a minute)."""
from c import *
H='D:/ApexOptions/research/ui30/doc195/20_work/'; X=[]
for p in sorted(glob.glob(H+'bench_???.pkl.gz')): X+=pickle.load(gzip.open(p,'rb'))
t=X[0]; print(len(X),{k:(type(v).__name__,(v if not hasattr(v,'__len__') or len(str(v))<90 else str(v)[:90])) for k,v in t.items()})
def closes(t):
    n=t['o']-t['i']; s=np.arange(60*(t['i']//60+1)-1-t['i'],n,60); s=s[s>0]; return s,t['path'][s].astype(float)
for nm,B in (('both',('apex_edge','spot_orb45')),('Pullback',('apex_edge',)),('Opening range',('spot_orb45',))):
    H4=[];H5=[];H6=[];lost=0
    for t in X:
        if t['book'] not in B or not t['opt']: continue
        s,c=closes(t); fin=np.isfinite(c); s,c=s[fin],c[fin]; S=t['opt']['sup'][0][0] if t['opt']['sup'] else None; Z=t['opt']['res'][0][0] if t['opt']['res'] else None
        if S:
            u=np.flatnonzero(c*1.0007<S)
            if len(u):
                k=u[0]
                if k+1<len(c):
                    if c[k+1]*.9985<S: H4.append((t['day'],100*.9985*(t['x']-c[k+1])/t['e'])); lost+=t['x']<=t['e']
                    else: H5.append((t['day'],100*.9985*(t['x']-c[k+1])/t['e']))
        if Z:
            u=np.flatnonzero(c*.9985>Z)
            if len(u): H6.append((t['day'],100*.9985*(t['x']-c[u[0]])/t['e']))
    for q,H_ in (('support lost at two minute closes running',H4),('lost, back at the next close',H5),('resistance passed at a close',H6)):
        r,m,n=days(H_); print(nm,q,len(H_),'trades',n,'days | holding on added',round(np.mean([h[1] for h in H_]),2),m.round(2))
