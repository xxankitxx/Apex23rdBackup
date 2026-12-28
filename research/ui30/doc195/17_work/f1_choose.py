"""Choice of the movement and of the form, on October and November only, leaving out one day at a time."""
from f0 import *
A8={"opt":np.array([1,2,3.5,6,10,16,25,40.]),"idx":np.array([3,6,10,18,30,50,80,120.])}
def parts(kind):
    a,d=load(kind,"fit")
    if kind=="opt": m=a[:,14:20]; U,Dn=a[:,20:24],a[:,24:28]; P=a[:,6]; s=a[:,0]; e=a[:,8]; c=a[:,1]
    else: m=a[:,3:9]; U,Dn=a[:,9:13],a[:,13:17]; P=a[:,1]; s=a[:,0]; e=None; c=None
    return a,d,m,U,Dn,P,s,e,c
from f0 import math
Phi2=np.vectorize(lambda x: math.erfc(x/math.sqrt(2)))
def cv(xu,xd,ru,rd,yu,yd,day,groups=None,split=False):
    """xu, xd: how far the price got, in the unit used (case); ru, rd: asked distance in the same unit (case, 8). Returns mean squared error."""
    err=np.zeros(ru.shape); erd=np.zeros(rd.shape); g=np.zeros(len(day),int) if groups is None else groups
    for d in np.unique(day):
        t=day==d
        for q in np.unique(g):
            tr=~t&(g==q); te=t&(g==q)
            if not te.any(): continue
            if split: su,sd=surv(xu[tr]),surv(xd[tr])
            else: su=sd=surv(np.r_[xu[tr],xd[tr]])
            err[te]=(su(ru[te])-yu[te])**2; erd[te]=(sd(rd[te])-yd[te])**2
    return np.r_[err,erd]
print("kind | window | always the same | points only | % of price | textbook with each movement | counted with each movement")
res={}
for kind in ("opt","idx"):
    a,d,m,U,Dn,P,s,e,c=parts(kind); q=A8[kind]; print(kind,"cases",len(a),"days",len(set(d)))
    for h in range(4):
        ok=np.isfinite(U[:,h])&np.isfinite(Dn[:,h])&(m>0).all(1); u,dn,mm,dd,pp,ss=U[ok,h],Dn[ok,h],m[ok],d[ok],P[ok],s[ok]
        Q=np.repeat(q[None],ok.sum(),0); yu,yd=(u[:,None]>=Q-1e-6).astype(float),(dn[:,None]>=Q-1e-6).astype(float); L={}
        base=np.zeros((2*len(u),8))
        for x in np.unique(dd): t=dd==x; b=np.r_[yu[~t],yd[~t]].mean(0); base[np.r_[t,t]]=0; base[:len(u)][t]=(b-yu[t])**2; base[len(u):][t]=(b-yd[t])**2
        L["points only"]=base                                     # counting by distance alone = one share for each asked distance
        flat=np.r_[yu,yd].mean(); L["always the same"]=(flat-np.r_[yu,yd])**2
        L["% of price"]=cv(u/pp,dn/pp,Q/pp[:,None],Q/pp[:,None],yu,yd,dd)
        for i in range(6):
            M=mm[:,i]*math.sqrt(HM[h]); r=Q/M[:,None]; L["book %d"%i]=np.r_[(Phi2(r)-yu)**2,(Phi2(r)-yd)**2]; L["count %d"%i]=cv(u/M,dn/M,r,r,yu,yd,dd)
        res[kind,h]=(L,u,dn,mm,dd,pp,ss,Q,yu,yd,ok)
        print(kind,"%4.1f min n %d"%(HM[h],len(u)),"%.5f %.5f %.5f |"%tuple(L[k].mean() for k in ("always the same","points only","% of price"))," ".join("%.5f"%L["book %d"%i].mean() for i in range(6)),"|"," ".join("%.5f"%L["count %d"%i].mean() for i in range(6)))
    tot=[np.mean([res[kind,h][0]["count %d"%i].mean()/res[kind,h][0]["points only"].mean() for h in range(4)]) for i in range(6)]
    print(kind,"error against 'points only', mean of four windows:"," ".join("%.4f"%x for x in tot),"best:",MV[int(np.argmin(tot))])
import pickle; pickle.dump({k:(v[1],v[2],v[3],v[4],v[5],v[6],v[7],v[8],v[9],v[10]) for k,v in res.items()},open("f1.pkl","wb"))
