import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30/agents/16_work','D:/ApexOptions/research/loss30/agents/25_work']
import numpy as np, pandas as pd, sqlite3, rules as RR
src=open('D:/ApexOptions/research/shadow30/agents/16_work/two_year.py',encoding='utf8').read().split("def exits(")[0]; exec(src)
W='D:/ApexOptions/research/loss30/agents/25_work/'; n=int(sys.argv[1]); N=int(sys.argv[2]); END=360
days=sorted(d for (d,) in con.execute("select distinct substr(ts,1,10) from bars where kind='opt' and interval='1minute'") if d<'2026-10-17'); di={d:i for i,d in enumerate(days)}
def bracket(o,i,st,tg,a=None):
    """bought at the open of minute i"""
    e=o[i,0]; w=o[i:min(i+30,END)]; s=w[:,2]<=e*(1-st/100); t=w[:,1]>=e*(1+tg/100); h=s|t
    if h.any():
        j=int(h.argmax()); r=(min(e*(1-st/100),w[j,0]) if j else e*(1-st/100)) if s[j] else e*(1+tg/100)
    else: j=len(w)-1; r=w[-1,3]
    return (r/e-1)*100-COST,i+j,(w[:,1].max()/e-1)*100
out=[]; ctl=[]; rng=np.random.default_rng(7)
for d in days[n::N]:
    z=load(d)
    if z is None: continue
    s,O=z; c=s[:,3]; ex=EXP[d]==d; br=(20,50) if ex else (12,25); nd=(di[EXP[d]]-di[d]) if EXP[d] in di else max(0,len(pd.bdate_range(d,EXP[d]))-1)
    def pk(i,g,p):
        b=None; rr='call' if g>0 else 'put'
        for K in np.arange(round(c[i]/50)*50-150,round(c[i]/50)*50+151,50):
            itm=g*(c[i]-K); o=O.get((float(K),rr))
            if o is not None and -26<=itm<=160 and (o[p,0] if p<375 else 0)>=20 and (b is None or abs(itm)<b[0]): b=(abs(itm),(float(K),rr))
        return b and b[1]
    def px(g,i): k=pk(i,g,i); return None if k is None else (k,O[k][i,3],O[k][:,3])
    def tv(i):
        a,b=pk(i,1,i),pk(i,-1,i)
        return None if a is None or b is None else O[a][i,3]-max(0,c[i]-a[0])+O[b][i,3]-max(0,b[0]-c[i])
    S=RR.run(c,s[:,1],s[:,2],1,1,END-10,px,tv,ex,lambda i:nd*6.25+(375-i)/60)
    X={}
    for i in range(2,END-9):
        for g in(1,-1):
            k=pk(i-1,g,i)
            if k: X[(i,g)]=bracket(O[k],i,*br)
    for i,g in X:
        if rng.random()<.25: ctl.append((d,i,g,X[(i,g)][0],ex,X[(i,g)][2]))
    def pair(i):
        a,b=pk(i,1,i+1),pk(i,-1,i+1); e=i+1
        if a is None or b is None: return None
        A,Bb=O[a],O[b]; cl=A[:,3]/A[e,0]/2+Bb[:,3]/Bb[e,0]/2; w=cl[e:min(e+30,END)]; st,tg=(15,30) if ex else (8,15); h=(w<=1-st/100)|(w>=1+tg/100); j=int(h.argmax()) if h.any() else len(w)-1
        return (w[j]-1)*100-COST,e+j,(w.max()-1)*100
    for i in range(30,END-10,8):
        q=pair(i)
        if q: ctl.append((d,i,0,q[0],ex,q[2]))
    for (r,x),v in S.items():
        free=-1
        for i,g in sorted(v):
            if i<free: continue
            e=i+1
            if r=='R6':
                q=pair(i)
                if q is None: continue
                out.append((d,r,x,i,0,q[0],q[2],ex,np.nan)); free=q[1]+1
            elif (e,g) in X: q=X[(e,g)]; out.append((d,r,x,i,g,q[0],q[2],ex,X.get((e,-g),(np.nan,))[0])); free=q[1]+1
pd.DataFrame(out,columns='day rule X i sg x best exp opp'.split()).to_pickle(W+f'y{n}.pkl'); pd.DataFrame(ctl,columns='day i sg x exp best'.split()).to_pickle(W+f'yc{n}.pkl'); print(len(days),len(out))
