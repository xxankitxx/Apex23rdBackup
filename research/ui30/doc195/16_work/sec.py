# Last check: 46 recorded days, one price a second. sec.py <folder> <first> <last> <out> [seed]   (seed: made-up seconds, every second's step turned up or down by a coin)
#  A: the same visits and rules as build.py, to the second.   Q: the page's own test: zone w, touch within w after 2.5 w away, held 2.5 w back within 90 s, broken 2 w through.
from lib16 import *
import sys,time
S,a0,a1,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; seed=int(sys.argv[5]) if len(sys.argv)>5 else None; t0=time.time()
D0,B0,n0=load("spot"); D0,B0,n0=D0[-25:],B0[-25:],n0[-25:]; Z=[np.load(f"{S}/sec_{q}.npz") for q in (0,16,32)]; PX=np.concatenate([z["px"] for z in Z]).astype(float); AG=np.concatenate([z["age"] for z in Z]); D1=[str(d) for z in Z for d in z["days"]]
n1=np.array([375 if d>="2026-12-07" else 360 for d in D1])
if seed is not None:
    g=np.random.default_rng(seed); q=PX[:,900:23400]; st=np.diff(q,axis=1); st*=g.choice([-1.,1.],size=st.shape); PX[:,900:23400]=np.c_[q[:,:1],q[:,:1]+np.cumsum(st,1)]
B1=np.empty((len(D1),375,4))
for i in range(len(D1)):
    q=PX[i,900:23400].reshape(375,60); B1[i]=np.stack([q[:,0],q.max(1),q.min(1),q[:,-1]],1); B1[i,n1[i]:]=B1[i,n1[i]-1,3]
B=np.concatenate([B0,B1]); n=np.r_[n0,n1]; D=D0+D1; U=yard(B,n); rows=[]; pag=[]
def formula(rs,H,F,T,aH,dist):
    m=len(rs); return 100*(.2+.25*min(m/3,1)+sum(.35*min(t/6,1)+.2/(1+d/45) for t,d in rs)/m)*math.exp(-aH/TAU)*H/(H+F+.5*T)/(1+dist/6) if m else np.nan
def past(p,X,V,k,side,w):                                           # as Day.history, in seconds; w = zone width of this level
    H=F=T=0.; Hd=Fd=0; aH=aT=np.nan; rs=[]; other=None; own=-1
    for q,(kq,sq,oq,rq,uq) in enumerate(V):
        if sq!=side: other=(rq,oq) if oq<2 else other; continue
        age=(k-rq)/60; own=rq; aT=age; f=math.exp(-age/TAU) if age<HOR else 0
        if oq==1:
            Hd+=1; aH=age; H+=f
            if f: e=max(min(rq+300,(V[q+1][0] if q+1<len(V) else k)-1),rq); s=p[rq:e+1]; rs.append((max(((s.max()-X) if side>0 else (X-s.min())),0)/(w or uq/2.5),rq-kq))
        elif oq==0: Fd+=1; F+=f
        elif oq==3: T+=f
    return H,F,T,Hd,Fd,aH,aT,rs,int(other is not None and other[1]==0 and other[0]>own)
for i in range(25+a0,25+a1):
    if i>=len(D): break
    j0=i-25; m=n[i]; N=m*60; p=PX[j0,900:900+N]; blind=np.r_[0,np.cumsum(AG[j0,900:900+N]>60)] if seed is None else np.zeros(N+1); us=np.repeat(U[i,:m],60); h,l,c=B[i,:m,1],B[i,:m,2],B[i,:m,3]; q=n[i-1]
    L=levels(h,l,c,B[i-1,:q,1].max(),B[i-1,:q,2].min(),B[i-1,q-1,3]); O=[(25*x+12.5,0,0,-1,0) for x in range(int(math.floor((l.min()-12.5)/25)),int(math.ceil((h.max()-12.5)/25))+1)]
    dc=np.r_[0,np.cumsum(np.abs(np.diff(c)))]; PA=lambda k:float((dc[k-1]-dc[max(k-16,0)])/max(min(k-1,15),1)/U[i,k]) if k>1 else np.nan; rmx,rmn=np.maximum.accumulate(p),np.minimum.accumulate(p); last=N-1801
    v=4.; al=1-math.exp(-math.log(2)/1200); W=np.empty(N); mv=np.abs(p[15:]-p[:-15])                                # the page's zone width
    for t in range(N):
        if t>=30: v+=al*(mv[t-15]-v)
        W[t]=max(1.5,min(6.,max(5.,v)/2))
    ev=[]; life=[]; ALL=L+O
    L=[v for v in L if (v[1]+1)*60<last]; ALL=L+O
    for x,(X,b,kd,mk,fs) in enumerate(ALL):
        s0=(b+1)*60 if b else 0; far=np.flatnonzero(np.abs(p-X)>=us); lo=np.flatnonzero(p<=X); hi=np.flatnonzero(p>=X); t=s0; V=[]; alive=(mk+1+HOR)*60 if kd==SWG else 10**9
        while True:
            j=np.searchsorted(far,t)
            if j==len(far): break
            g=int(far[j]); s=1 if p[g]>X else -1
            if kd==DEX and s!=fs: break
            arr=lo if s>0 else hi; j=np.searchsorted(arr,g+1)
            if j==len(arr): break
            k=int(arr[j])
            if k>alive or k>last: break
            u=us[k]; seg=(p[k:min(k+3601,N)]-X)*s; g1,b1=seg>=u,seg<=-u; y=int(g1.argmax()) if g1.any() else 10**6; z=int(b1.argmax()) if b1.any() else 10**6; r=k+min(y,z) if min(y,z)<10**6 else min(k+3600,N-1); o=1 if y<z else 0 if z<y else 2
            if blind[r+1]-blind[k]>0: o=2
            V.append((k,s,o,r,u)); t=r+1; alive=r+HOR*60 if kd==SWG else alive
            if kd==DEX: break
        for j,(k,s,o,r,u) in enumerate(V): ev.append([k,s,X,b,kd,u,o,r,x,j,mk,1,fs==s])
        life.append((X,(mk+5)*60 if kd in (DEX,SWG) else s0,(max([(mk+1+HOR)*60]+[q[3]+HOR*60 for q in V]) if kd==SWG else 10**9),kd,V))
        # the page's own test at this level
        w=W[s0]; d=(p-X)/w; FA=np.flatnonzero(np.abs(d)>=2.5); IN=np.flatnonzero(np.abs(d)<=1); t=s0; V2=[]; tt=0; die=s0+900 if kd==SWG else 10**9
        while True:
            j=np.searchsorted(FA,t)
            if j==len(FA): break
            g=int(FA[j]); arm=1 if d[g]>0 else -1; j=np.searchsorted(IN,g+1)
            if j==len(IN): break
            k=int(IN[j]); seg=d[g:k]*arm; cr=np.flatnonzero(seg<=-2.5)                       # jumped to the other side without a touch
            if cr.size: t=g+int(cr[0]); continue
            if k>die or k>last: break
            q=d[k+1:k+91]*arm; y=np.flatnonzero(q>=2.5); z=np.flatnonzero(q<=-2); y=int(y[0]) if y.size else 10**6; z=int(z[0]) if z.size else 10**6; o=1 if y<z else 0 if z<y else 3; r=k+1+(min(y,z) if o<3 else 90)
            if blind[min(r,N-1)+1]-blind[k]>0: o=2
            H,F,T,Hd,Fd,aH,aT,rs,fl=past(p,X,V2,k,arm,w); x0=d[k]*arm; h45=len(rs); f45=sum(1 for q in V2 if q[1]==arm and q[2]==0 and k-q[3]<2700); t45=sum(1 for q in V2 if q[1]==arm and q[2]==3 and k-q[3]<2700)
            km=k//60; ex=0
            if kd==0:
                near=.4*us[k]; ex=int(any(abs(X-LX)<near and fr<=k<=to for LX,fr,to,kk,_ in life if kk not in (0,HUN,FIF,DEX)) or abs(rmx[max(k-1,0)]-X)<near or abs(rmn[max(k-1,0)]-X)<near)
            pag.append((i,kd,int(kd>0),ex,arm,k,o,r-k,x0,h45,f45,t45,aH,formula(rs,H,F,T,aH,abs(x0)),1-.5**(H+F+.5*T),w,Hd,Fd,arm*(p[k+300]-p[k]),arm*(p[min(k+1800,N-1)]-p[k]),PA(km),X)); V2.append((k,arm,o,r,w)); t=r; die=r+2700
    ev=[e for e in ev if e[8]<len(L)]; ev.sort(key=lambda e:(e[0],e[3],e[8])); keep=[]
    for e in ev:
        for f in reversed(keep):
            if e[0]-f[0]>60: keep.append(e); break
            if f[1]==e[1] and abs(f[2]-e[2])<=.25*e[5]: f[4]|=e[4]; f[11]+=1; f[12]|=e[12]; break
        else: keep.append(e)
    for x in range(len(L),len(ALL)): keep+=[[k,s,ALL[x][0],0,0,u,o,r,x,j,-1,1,0] for j,(k,s,o,r,u) in enumerate(life[x][4])]
    for k,s,X,b,kd,u,o,r,x,j,mk,nk,og in keep:
        km=k//60; ex=0; near=.4*u
        if kd==0: ex=int(any(abs(X-LX)<near and fr<=k<=to for LX,fr,to,kk,_ in life[:len(L)] if kk not in (HUN,FIF,DEX)) or abs(rmx[k-1]-X)<near or abs(rmn[k-1]-X)<near)
        H,F,T,Hd,Fd,aH,aT,rs,fl=past(p,X,life[x][4][:j],k,s,None); z=lambda t:np.nan if blind[k+t+1]-blind[k]>0 else s*(p[k+t]-p[k]); tr=[q for q,_ in rs]; de=[q for _,q in rs]
        rows.append((i,kd,X,s,km,mk,u,o,(r-k)/60,p[k],0,z(600),z(1800),j,H,F,T,Hd,Fd,aH,aT,np.mean(tr) if tr else np.nan,np.mean(de) if de else np.nan,formula(rs,H,F,T,aH,0),len(rs),fl,nk,ex,s*(p[max(k-600,0)]-X),int(kd>0),int(og),PA(km)))
COL="day kind X side k born U out r c0 inside m10 m30 seq H F T Hd Fd ageH ageT travel delay S held45 flip nk ex app10 named orig pace".split(); QC="day kind named ex side k out took x held45 broke45 stall45 ageH S D w Hd Fd m5 m30 pace X".split()
A=np.array(rows,float); Q=np.array(pag,float); np.savez_compressed(out,M=np.zeros((0,11),"f4"),mcol=np.array("day t named side d move k out inside m30 U".split()),P=np.zeros((0,15),"f4"),pcol=np.array("day t px U ds Ss Ds ks dr Sr Dr kr n10 n30 p10".split()),A=A.astype("f4"),col=np.array(COL),Q=Q.astype("f4"),qcol=np.array(QC),days=np.array(D)); print("days",D[25+a0],"to",D[min(25+a1,len(D))-1],"visits",int((A[:,29]==1).sum()),"ordinary",int(((A[:,29]==0)&(A[:,27]==0)).sum()),"| page test: levels",int((Q[:,2]==1).sum()),"ordinary",int(((Q[:,2]==0)&(Q[:,3]==0)).sum()),"| U",round(float(np.median(A[:,6])),1),"w",round(float(np.median(Q[:,15])),2),round(time.time()-t0,1),"s")
