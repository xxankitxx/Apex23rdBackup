import sys,warnings; warnings.simplefilter('ignore'); sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, numpy as np, pickle
from rules import *
T=B.trades(); rng=np.random.default_rng(8)
def uniq(x): x=x.sort_values(['day','t_in'],kind='stable').copy(); x['k']=x.day+x.rr+x.strike.astype(str)+(x.t_in//20).astype(int).astype(str); return x.drop_duplicates('k')
ap=T[T.book=='apex_edge'].copy(); ap['k']=ap.day+ap.rr+ap.strike.astype(str)+(ap.t_in//20).astype(int).astype(str)
al=T[T.book.isin(['apex_edge','edge_bracket_only'])]; al=pd.concat([ap,uniq(al)]).drop_duplicates('k'); ot=al[al.book!='apex_edge']
fam=T[T.book.isin(['spot_pb45'])|T.book.str.startswith('t28')].copy(); fam=fam.drop_duplicates(['day','rr','strike','t_in','t_out']); fam['k']=fam.day+fam.rr+fam.strike.astype(str)+(fam.t_in//30).astype(int).astype(str)+(fam.t_out//30).astype(int).astype(str); fam=fam.drop_duplicates('k')
SETS={'apex_edge':ap,'others same exits':ot,'pb45':uniq(T[T.book=='spot_pb45']),'t28 family distinct':fam[fam.book!='spot_pb45']}
fl={}
def fut(d):
    if d not in fl:
        fl.clear()
        try: z=np.load(f'D:/ApexOptions/data/research/fastlab/{d}.npz',allow_pickle=True); fl[d]=(z['fmid'].astype(float))
        except Exception: fl[d]=None
    return fl[d]
import os
P=pickle.load(open('paths.pkl','rb')) if os.path.exists('paths.pkl') else {}
for nm,S in SETS.items():
    if nm in P: continue
    L=[]
    for d,g in S.sort_values('day').groupby('day'):
        D=B.day(d); f=fut(d)
        for r in g.itertuples():
            k=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); s=1 if r.rr=='CE' else -1; e=min(j+3,B.N)
            b=(D.bid[k,i:e]/r.entry-1)*100; sp=s*(D.spot[i:e]-D.spot[i]).astype(float); bq,aq=D.bidq[k,i:e],D.askq[k,i:e]; bs=bq/np.maximum(1,bq+aq)
            gp=None if f is None else s*(f[max(0,i-900):e-900]-D.spot[max(900,i):e])
            if gp is not None and len(gp)!=len(b): gp=np.r_[np.full(len(b)-len(gp),np.nan),gp] if len(gp)<len(b) else gp[:len(b)]
            L.append((d,r.k,b.astype(float),sp,bs,gp,j-i))
    P[nm]=L
pickle.dump(P,open('paths.pkl','wb'))
def run(L,fn,v):
    out=[]
    for d,k,b,sp,bs,gp,n in L:
        base=b[n]-.3; 
        if n<5 or not np.nanmax(b[:n])>=ARM: out.append((d,base,base,-1,np.nan)); continue
        t=fn(b[:n],sp[:n],bs[:n],None if gp is None else gp[:n],v)
        if t is None or t+2>=n: out.append((d,base,base,-1,np.nan)); continue
        out.append((d,base,b[t+2]-.3,t,np.nan))
    return null(L,out)
def null(L,out):
    arm=[int(np.argmax(np.fmax.accumulate(x[2][:x[6]])>=ARM)) if x[6]>=5 and np.nanmax(x[2][:x[6]])>=ARM else -1 for x in L]
    wait=np.array([o[3]-a if o[3]>=0 else 10**7 for o,a in zip(out,arm) if a>=0]); r=[]
    for x,o,a in zip(L,out,arm):
        if a<0: r.append(o[:4]+(np.zeros(2000),)); continue
        t=a+rng.choice(wait,2000)+2; b=x[2]; n=x[6]; r.append(o[:4]+(np.where(t<n,b[np.minimum(t,n)]-.3-o[1],0.),))
    return r
def st(o,days=None):
    o=[x for x in o if days is None or x[0] in days]; a=np.array([x[1] for x in o]); c=np.array([x[2] for x in o]); f=np.array([x[3]>=0 for x in o]); 
    rs=sum((np.asarray(x[4]) for x in o),np.zeros(2000)); g=(c-a).sum()
    return dict(n=len(o),ch=int(f.sum()),chd=len({x[0] for x in o if x[3]>=0}),saved=int(((a<=0)&(c>0)).sum()),lost=int(((a>0)&(c<=0)).sum()),lb=int((a<=0).sum()),la=int((c<=0).sum()),cutw=int((f&(a>0)&(c<a)).sum()),bett=int((f&(c>a)).sum()),gain=g,mean=c.mean(),base=a.mean(),p=(rs<g).mean(),rm=rs.mean())
if __name__=='__main__':
    for nm in P:
        L=P[nm]; ds=sorted({x[0] for x in L}); odd,even=set(ds[::2]),set(ds[1::2]); P[nm]=L; print(f"\n== {nm}: {len(L)} trades {len(ds)} days, mean {np.mean([x[2][x[6]]-.3 for x in L]):+.2f}, up5 {sum(np.nanmax(x[2][:x[6]+1])>=5 for x in L)}")
        for rn,(fn,vs) in RULES.items():
            res={}
            for v in vs:
                o=run(L,fn,v); res[v]=o; s=st(o); so,se=st(o,odd),st(o,even)
                print(f"{rn:18}{v:6} sold early {s['ch']:3} on {s['chd']:2}d better {s['bett']:3} | losers saved {s['saved']:2} winners lost {s['lost']:2} winners cut {s['cutw']:2} | lost {s['lb']}->{s['la']} | sum gain {s['gain']:+7.1f} (odd {so['gain']:+.0f} even {se['gain']:+.0f}) mean {s['base']:+.2f}->{s['mean']:+.2f} | same waits at random {s['rm']:+.0f}, rule better in {s['p']:.2f}")
            a=max(vs,key=lambda v:st(res[v],odd)['gain']); b=max(vs,key=lambda v:st(res[v],even)['gain']); print(f"   chosen on odd {a}: even days {st(res[a],even)['gain']:+.1f} | chosen on even {b}: odd days {st(res[b],odd)['gain']:+.1f}")
