# All visits of all days into tables. build.py <spot|fut> <first day> <last day> <out> [seed of made-up days]
#  A: one row a visit (levels and ordinary prices)   M: second control, every 10 minutes   P: the score's points, every 10 minutes
from lib16 import *
import sys,time
t0=time.time(); which,a,z,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; seed=int(sys.argv[5]) if len(sys.argv)>5 else None
D,B,n=load(which)
if seed is not None: B=fake(B,n,seed)
U=yard(B,n); z=min(z,len(D)); rows=[]; mir=[]; pts=[]; t1=time.time()
for i in range(max(a,20),z):
    m=n[i]; h,l,c=B[i,:m,1],B[i,:m,2],B[i,:m,3]; u=U[i]; q=n[i-1]; dc=np.r_[0,np.cumsum(np.abs(np.diff(c)))]; PA=lambda k:float((dc[k-1]-dc[max(k-16,0)])/max(min(k-1,15),1)/u[k]); L=levels(h,l,c,B[i-1,:q,1].max(),B[i-1,:q,2].min(),B[i-1,q-1,3]); NL=len(L)
    O=[(25*x+12.5,0,0,-1,0) for x in range(int(math.floor((l.min()-12.5)/25)),int(math.ceil((h.max()-12.5)/25))+1)]
    G=Day([v[0] for v in L+O],h,l,c,u); ev=[]; life=[]; C=G.c
    for x,(X,b,kd,mk,fs) in enumerate(L):
        V=G.visits(x,b,first=True,only=fs) if kd==DEX else G.visits(x,b,ttl=HOR,born=mk) if kd==SWG else G.visits(x,b)
        for j,(k,s,o,r,uk) in enumerate(V): ev.append([k,s,X,b,kd,uk,o,r,x,j,mk,1,fs==s])
        life.append((X,mk+5 if kd in (DEX,SWG) else b+1,(max([mk+HOR]+[v[3]+HOR for v in V]) if kd==SWG else 10**9),kd,V))
    # two levels within a quarter U touched in the same minute from the same side are one visit: the oldest level keeps the record
    ev.sort(key=lambda e:(e[0],e[1],e[3],e[8])); keep=[]
    for e in ev:
        for f in reversed(keep):
            if f[0]!=e[0]: keep.append(e); break
            if f[1]==e[1] and abs(f[2]-e[2])<=.25*e[5]: f[4]|=e[4]; f[11]+=1; f[12]|=e[12]; break
        else: keep.append(e)
    for k,s,X,b,kd,uk,o,r,x,j,mk,nk,og in keep:
        rows.append((i,kd,X,s,k,mk,uk,o,r,C[k],int(r==k),s*(C[k+10]-C[k]),s*(C[k+30]-C[k]),j)+G.history(X,life[x][4][:j],k,s)+(nk,0,s*(C[max(k-10,0)]-X),1,int(og),PA(k)))
    LX=np.array([v[0] for v in life]); FR=np.array([v[1] for v in life]); TO=np.array([v[2] for v in life]); KD=np.array([v[3] for v in life]); big=~np.isin(KD,(HUN,FIF,DEX))
    rmx,rmn=np.maximum.accumulate(h),np.minimum.accumulate(l)
    for y,v in enumerate(O):
        X=v[0]; V=G.visits(NL+y,0)
        for j,(k,s,o,r,uk) in enumerate(V):
            near=.4*uk; ex=(big&(np.abs(LX-X)<near)&(FR<=k)&(k<=TO)).any() or abs(rmx[k-1]-X)<near or abs(rmn[k-1]-X)<near
            rows.append((i,0,X,s,k,-1,uk,o,r,C[k],int(r==k),s*(C[k+10]-C[k]),s*(C[k+30]-C[k]),j)+G.history(X,V[:j],k,s)+(1,int(ex),s*(C[max(k-10,0)]-X),0,0,PA(k)))
    for t in range(15,m-31,10):                                     # second control
        p,w=C[t],G.u[t]; ok=(FR<=t+1)&(TO>=t)&(KD!=DEX); X=np.r_[LX[ok],rmx[t],rmn[t]]
        for s in (1,-1):                                            # s=+1: the level lies below (support)
            d=(p-X)*s; d=d[d>0]
            if not d.size: continue
            d=float(d.min())
            if not .75*w<=d<=2.5*w or (np.abs(X-(p+s*d))<.4*w).any(): continue     # p+s*d: the same distance on the other side
            for nm,sd in ((1,s),(0,-s)):
                X1=p-sd*d; hit=np.flatnonzero(l[t+1:t+31]<=X1) if sd>0 else np.flatnonzero(h[t+1:t+31]>=X1); k,o,ins,m30=-1,2,0,np.nan
                if hit.size:
                    k=t+1+int(hit[0])
                    if k<=m-31: o,r=G.race(X1,k,sd); ins=int(r==k); m30=sd*(C[k+30]-C[k])
                mir.append((i,t,nm,sd,d/w,sd*(C[t-10]-p)/w,k,o,ins,m30,w))
    TV=[(X,v) for X,_,_,_,V in life for v in V if v[2]==1]           # every bounce of the day: the points of the score at the close of minute t
    if TV:
        TX=np.array([x for x,_ in TV]); TS=np.array([v[1] for _,v in TV]); TR=np.array([v[3] for _,v in TV]); VV={X:V for X,_,_,_,V in life if V}
        for t in range(20,m-31,10):
            p,w=C[t],G.u[t]/2.5; got=[]
            for s in (1,-1):
                q=(TS==s)&(TR<=t)&(t-TR<HOR)&((p-TX)*s>=0)
                if not q.any(): got.append((np.nan,)*4); continue
                X=float(TX[q][np.abs(TX[q]-p).argmin()]); r=G.history(X,[v for v in VV[X] if v[3]<=t],t,s); got.append((abs(p-X),r[9]/(1+abs(p-X)/(6*w)),1-.5**(r[0]+r[1]+.5*r[2]),r[10]))
            pts.append((i,t,p,w*2.5)+got[0]+got[1]+(C[t+10]-p,C[t+30]-p,p-C[t-10]))
COL="day kind X side k born U out r c0 inside m10 m30 seq H F T Hd Fd ageH ageT travel delay S held45 flip nk ex app10 named orig pace".split()
MC="day t named side d move k out inside m30 U".split(); PC="day t px U ds Ss Ds ks dr Sr Dr kr n10 n30 p10".split()
A=np.array(rows,float); np.savez_compressed(out,A=A.astype("f4"),col=np.array(COL),M=np.array(mir,"f4"),mcol=np.array(MC),P=np.array(pts,"f4"),pcol=np.array(PC),days=np.array(D)); w=A[:,COL.index("named")]==1
print(which,seed,"days",max(a,20),"to",z-1,"levels",int(w.sum()),"ordinary",int((~w).sum()),"usable",int((~w&(A[:,COL.index("ex")]==0)).sum()),"pairs",len(mir)//2,"points",len(pts),"| load",round(t1-t0,1),"work",round(time.time()-t1,1),"s",flush=True)
