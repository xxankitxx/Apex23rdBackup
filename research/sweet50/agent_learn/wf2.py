import sys; sys.path[:0]=['D:/ApexOptions/research/sweet50','D:/ApexOptions/research/sweet50/agent_learn']
import quick as Q, bench as B, numpy as np
from b2 import *
cur=[]
class C2(Pol):
    feat=True
    def init(p): cur.append(p); p.K=[]
    def day(p,s): p.K.append(skill(s.past))
    def go(p,s): return None
Q.run(C2); p=cur[0]; Pk=B.load(); p.B._close((0,0,Pk["data"][Pk["days"][-1]]["sum"])); H=p.B.H; R=[]
for n in range(3,len(H)):
    d=H[n]; k=p.K[n]; ks=np.array([k.get(b,0) for b in d.book]); g=[b.startswith(("c20","apex","edge","spot_orb","fx","ch_","t28")) for b in d.book]
    for q in np.where(g)[0]:
        t=d.i[q]; m=(d.i<t)&(d.i>t-900)&(d.book!=d.book[q]); sm=d.rr==d.rr[q]; bad=ks<-.3
        S={b for b in d.book[m&sm&bad]}; O={b for b in d.book[m&~sm&bad]}; gd=ks>.5; GS={b for b in d.book[m&sm&gd]}; GO={b for b in d.book[m&~sm&gd]}
        R.append((n,d.book[q] in PAIR,min(max(d.r[q],-15),25),len(S)-len(O),d.X[q,12],len(GS)-len(GO),d.X[q,10]-d.X[q,11],d.r[q],t//900*2+(d.rr[q]>0)))
R=np.array(R,float)
def show(nm,v,cuts):
    e=[-1e9]+list(cuts)+[1e9]
    for who,u in (("trend",R[:,1]>=0),("pair",R[:,1]==1)):
        out=[]
        for a,b in zip(e,e[1:]):
            m=u&(v>a)&(v<=b); x=R[m]
            # one lesson per day, 15 minutes and side
            key=x[:,0]*1000+x[:,8]; z=[x[key==c,2].mean() for c in np.unique(key)]
            out.append("(%g,%g] n%d lessons%d avg %+.2f halves %+.2f %+.2f"%(a if a>-1e8 else -99,b if b<1e8 else 99,m.sum(),len(z),np.mean(z) if z else 0,x[x[:,0]<15,2].mean() if len(x) else 0,x[x[:,0]>=15,2].mean() if len(x) else 0))
        print(nm,who,*out,sep="\n    ")
show("bad books same minus other",R[:,3],(-5,-1,1,5)); show("all paper avg last hour",R[:,4],(-1.5,-.5,.5,1.5)); show("good books same minus other",R[:,5],(-3,0,3))
