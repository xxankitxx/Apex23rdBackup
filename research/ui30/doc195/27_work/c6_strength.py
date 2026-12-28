# agent 08: does the printed "strength" say whether a level holds? My own level engine, written from the document's text, not from the page's file.
# Fixed before looking: index second by second (books25dec/px, NIFTY|SPOT), 46 days. My levels: every 50-point number in the day's range, the day before's high,
# low and close, and turning points of the last 10 minutes (known only 5 minutes after they happen). Width w = half the average 15-second swing (20-min half-life), 2.5 to 6.
# Visit: price was 2.5 w away on one side, comes back inside w. Held = 2.5 w away again on that side within 90 s. Broke = 2 w through. Else stalled.
# Strength exactly as the text says, from tests finished BEFORE the visit began. Question: held share at 40 or more against under 20. Whole days redrawn 2,000 times.
import hdr; from hdr import *
import numpy as np
a0,a1,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T0=time.time()
X=R+"research/books25dec/px/"; days=sorted(f[:-4] for f in os.listdir(X) if f.endswith(".npz")); V=[];M=[]
def day(d):
    z=np.load(X+d+".npz"); K=[str(k) for k in z["keys"]]; i=K.index("NIFTY|SPOT"); p=z["a"][i,:,0].astype(float); g=z["age"][i]
    p=np.where((p>0)&(g<=10),p,np.nan); return p[900:900+22500] if len(p)>=23400 else p[:22500]      # 09:15 to 15:30
def rate(H,F,O,t,dist):
    H=[h for h in H if t-h[0]<2700];F=[x for x in F if t-x<2700];O=[x for x in O if t-x<2700]
    h=sum(math.exp(-(t-x[0])/900) for x in H);f=sum(math.exp(-(t-x)/900) for x in F);o=sum(math.exp(-(t-x)/900) for x in O); m=h+f+.5*o
    if not m: return 0,None,0
    D=1-.5**m
    if not H: return D,None,0
    n=len(H);q=sum(.35*min(x[1](t)/6,1)+.2/(1+x[2]/45) for x in H)/n
    return D,100*(.2+.25*min(n/3,1)+q)*math.exp(-(t-H[-1][0])/900)*h/m/(1+dist/6),n
for q in range(a0,min(a1+1,len(days))):
    p=day(days[q]); n=len(p); ok=np.isfinite(p)
    if ok.sum()<15000: print("thin",days[q],int(ok.sum())); continue
    idx=np.maximum.accumulate(np.where(ok,np.arange(n),0)); p=p[idx]; p=np.where(np.isfinite(p),p,p[np.flatnonzero(np.isfinite(p))[0]])
    s=4.;w=np.empty(n);al=1-math.exp(-math.log(2)/1200);dv=np.abs(p-np.concatenate([np.full(15,np.nan),p[:-15]]))
    for i in range(n):
        if i>=30: s+=al*(dv[i]-s)
        w[i]=min(6,max(2.5,s/2))
    L=[(50.*k,0) for k in range(int(p.min()//50),int(p.max()//50)+2)]
    if q:
        y=day(days[q-1]); y=y[np.isfinite(y)]
        if len(y): L+=[(float(y.max()),0),(float(y.min()),0),(float(y[-1]),0)]
    for i in range(300,n-300,30):                                   # turning points: highest or lowest of ten minutes, known five minutes later
        seg=p[i-300:i+301]
        for v,j in ((seg.max(),int(seg.argmax())),(seg.min(),int(seg.argmin()))):
            if abs(j-300)<=15: L.append((float(v),i+300))
    L.sort(key=lambda x:x[1]); keep=[]
    for v,t in L:
        if all(abs(v-u[0])>w[min(t,n-1)]*2 for u in keep): keep.append((v,t))
    tested={}
    for v,t0 in keep:
        x=(p-v)/w; far=np.abs(x)>=2.5; near=np.abs(x)<=1; T=t0; H={1:[],-1:[]};F={1:[],-1:[]};O={1:[],-1:[]}; tested[v]=(H,F,O,t0)
        while True:
            j=np.flatnonzero(far[T:]);
            if not len(j): break
            a=T+j[0]; j=np.flatnonzero(near[a:])
            if not len(j): break
            t=a+j[0]; side=1 if x[t-1]>0 else -1                      # the side it came from: the last second before the touch
            b=np.flatnonzero(far[a:t]); side=1 if x[a+b[-1]]>0 else -1
            D,S,k=rate(H[side],F[side],O[side],t,abs(x[t])); bad=sum(t-z<2700 for z in F[side])+sum(t-z<2700 for z in O[side])
            y=x[t+1:t+91]*side; hold=np.flatnonzero(y>=2.5); brk=np.flatnonzero(y<=-2); h=hold[0] if len(hold) else 999; r=brk[0] if len(brk) else 999
            if len(y)<90 and min(h,r)==999: break
            if h<r:
                e=t+1+h; how="held"; H[side].append((e,(lambda t2,e=e,side=side,v=v:float(max(0,((p[e:max(e+1,min(t2+1,e+301))]-v)*side).max()/w[e]))),e-t)); T=e
            elif r<h: e=t+1+r; how="broke"; F[side].append(e); T=e
            else: e=t+90; how="stalled"; O[side].append(e); T=e+1
            V.append([q,int(t),side,float(x[t]*side),k,bad,S,round(D,3),how,round(float(w[t]),2)])
    for i in range(59,n-300,60):                                     # once a minute: the points of the futures half, and the next five minutes
        best={}
        for v,(H,F,O,t0) in tested.items():
            if t0>i: continue
            side=1 if p[i]>v else -1; d=abs(p[i]-v)
            if side in best and best[side][0]<=d: continue
            Hh=[z for z in H[side] if z[0]<=i and i-z[0]<2700]
            if not Hh: continue
            D,S,k=rate(Hh,[z for z in F[side] if z<=i],[z for z in O[side] if z<=i],i,d/w[i]); best[side]=(d,D*S/100)
        g=lambda s:best[s][1] if s in best else 0
        M.append([q,i,4.5*(g(1)-g(-1)),float(p[i+300]-p[i])])
json.dump({"V":V,"M":M},open(out,"w"),default=float); print(a0,a1,"visits",len(V),"minutes",len(M),round(time.time()-T0,1),"s")
