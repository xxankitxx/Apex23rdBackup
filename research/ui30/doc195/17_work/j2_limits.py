"""After the judgement: how the other formulas miss, and where the function stops holding. December, nothing is changed any more."""
from f0 import *
import sys,importlib.util,time
sys.dont_write_bytecode=True; sys.path.insert(0,"."); import chance_reached as C
sp=importlib.util.spec_from_file_location("reachcard","D:/ApexOptions/apex/engine/reach.py"); RC=importlib.util.module_from_spec(sp); sp.loader.exec_module(RC)
WN=["90 s","5 min","10 min","20 min"]; ST,RE=np.array(C.STEPS,float),np.array(C.REACHED,float)/C.LOOKS; T0=time.time()
def fn(d,mv,mins,us): return np.interp(np.abs(d)/((mv+us)/2*np.sqrt(mins)),ST,RE)
assert abs(fn(np.array([14.]),4.8,10,4.8)[0]*100-C.chance_reached(14,4.8,10,4.8))<1e-9
def line(P,Y,day):
    ds=sorted(set(day)); N=np.array([(day==x).sum() for x in ds]); G=np.array([(Y-P)[day==x].sum() for x in ds]); lo,hi=ratio_range(G,N); bn=np.minimum((P*10).astype(int),9); g=[(Y[bn==b].mean()-P[bn==b].mean(),(bn==b).sum(),b) for b in range(10) if (bn==b).any()]
    big=[x for x in g if x[1]>=100]; w=max(big,key=lambda x:abs(x[0])) if big else (np.nan,0,0); return "n %5d promised %5.1f seen %5.1f gap %+5.1f (%+.1f to %+.1f) mean gap of bins %.1f, widest %+.1f (bin %d-%d)"%(len(P),100*P.mean(),100*Y.mean(),100*(Y-P).mean(),100*lo,100*hi,100*sum(abs(a)*n for a,n,_ in g)/len(P),100*w[0],10*w[2],10*w[2]+10)
def both(a,cu,cd,h,D):
    m=np.isfinite(a[:,cu+h])&np.isfinite(a[:,cd+h]); return m,np.r_[D[m,0],D[m,1]],np.r_[a[m,cu+h]>=D[m,0]-1e-6,a[m,cd+h]>=D[m,1]-1e-6].astype(float)
g=np.random.default_rng(195018)
A,DA=load("opt","judge",None); I,DI=load("idx","judge"); part=sys.argv[1]
if part=="ways":
    for kind,a,d,lo,hi,us in (("option",A[A[:,2]==50],DA[A[:,2]==50],1,40,4.8),("NIFTY",I,DI,3,120,7.2)):
        D=np.exp(g.uniform(math.log(lo),math.log(hi),(len(a),2))); rec=(a[:,16] if kind=="option" else a[:,5]); cu,cd=(20,24) if kind=="option" else (9,13)
        for h in range(4):
            m,q,Y=both(a,cu,cd,h,D); r2=np.r_[rec[m],rec[m]]; day=np.r_[d[m],d[m]]; i=np.r_[np.flatnonzero(m),np.flatnonzero(m)]; w=np.r_[np.zeros(m.sum()),np.ones(m.sum())]; P={"this function":fn(q,r2*.7979,HM[h],us),"textbook":np.array([math.erfc(x/(max(s,1e-6)*math.sqrt(HM[h]))/math.sqrt(2)) for x,s in zip(q,r2)])}
            for nm,cc in (("reach card's formula",1.),("the same, slowed as for Pullback",RC.PB_SPEED_AFTER)):
                z=[]
                for k,x,ww in zip(i,q,w):
                    r=a[k]
                    if kind=="NIFTY": z.append(RC._touch(x,cc*math.sqrt(r[2]),HM[h],0.)); continue
                    dl,gm,th,v=r[10],r[11],r[12],r[13]
                    if not np.isfinite(dl+gm+th) or v<=0: z.append(np.nan); continue
                    dr=abs(th)/abs(dl)*(RC.EXPIRY_THETA_SHARE if r[8] else 1.); z.append(RC._touch(RC.need_points(x,dl,gm,ww==0),cc*math.sqrt(v*RC.FUT_OVER_SPOT_VAR),HM[h],-dr if ww==0 else dr))
                P[nm]=np.array(z)
            ok=np.isfinite(P["reach card's formula"])
            for nm,p in P.items(): dd=np.array([(((p-Y)**2-(P["this function"]-Y)**2)[ok&(day==x)]).mean() for x in sorted(set(day))]); print("%-6s %-6s %-33s"%(kind,WN[h],nm),line(p[ok],Y[ok],day[ok]),"| error %.5f, worse by %+.5f (%+.5f to %+.5f)"%(((p-Y)**2)[ok].mean(),dd.mean(),*rng_(dd)))
else:
    a50=A[:,2]==50; D=np.exp(g.uniform(0,math.log(40),(len(A),2)))
    print("PRICE USED (option 50 points in the money)")
    for nm,o in (("middle",20),("bid, what a sale gets",28),("last trade",36)):
        for h in range(4): a=A[a50]; m,q,Y=both(a,o,o+4,h,D[a50]); r2=np.r_[a[m,16],a[m,16]]*.7979; print("%-22s %-6s"%(nm,WN[h]),line(fn(q,r2,HM[h],4.8),Y,np.r_[DA[a50][m],DA[a50][m]]))
    print("OTHER STRIKES, usual movement left at 4.8")
    for o in (-50,0,100,150):
        k=A[:,2]==o; a=A[k]
        for h in (1,2,3): m,q,Y=both(a,20,24,h,D[k]); r2=np.r_[a[m,16],a[m,16]]*.7979; print("%4d points in the money, average minute change %.2f %-6s"%(o,r2.mean(),WN[h]),line(fn(q,r2,HM[h],4.8),Y,np.r_[DA[k][m],DA[k][m]]))
    print("TIME OF DAY, PACE, DECEMBER WEEKS, FAR TARGETS")
    for nm,a,d,cu,cd,us,DD,ri in (("option",A[a50],DA[a50],20,24,4.8,D[a50],16),("NIFTY",I,DI,9,13,7.2,np.exp(g.uniform(math.log(3),math.log(120),(len(I),2))),5)):
        rec=a[:,ri]*.7979; pace=np.digitize(rec,np.quantile(rec,[1/3,2/3])); tm=np.digitize(a[:,0],[2700,9900,14400]); wk=np.array([0 if x<"2026-12-09" else 1 if x<"2026-12-17" else 2 for x in d])
        for lab,grp,names in (("time",tm,["09:20-10:00","10:00-12:00","12:00-13:15","13:15-14:50"]),("pace",pace,["slow third (under %.1f)"%np.quantile(rec,1/3),"middle third","fast third (over %.1f)"%np.quantile(rec,2/3)]),("weeks",wk,["1 to 8 Dec","9 to 16 Dec","17 to 24 Dec"])):
            for v,n_ in enumerate(names):
                for h in (1,2): k=grp==v; m,q,Y=both(a[k],cu,cd,h,DD[k]); r2=np.r_[rec[k][m],rec[k][m]]; print("%-6s %-28s %-6s"%(nm,n_,WN[h]),line(fn(q,r2,HM[h],us),Y,np.r_[d[k][m],d[k][m]]))
        for h in range(4):                               # far targets, up and down apart: 2 to 3 times the usual way
            for w,nm2 in ((0,"up"),(1,"down")):
                c=(cu,cd)[w]; m=np.isfinite(a[:,cu+h]); q=2.25*(rec[m]+us)/2*math.sqrt(HM[h]); Y=(a[m,c+h]>=q); P=np.interp(2.25,ST,RE); ds=sorted(set(d)); N=[(d[m]==x).sum() for x in ds]; G=[(Y-P)[d[m]==x].sum() for x in ds]; print("%-6s far target (2.25 times the usual way) %-4s %-6s promised %.1f seen %.1f (%d of %d) gap %+.1f to %+.1f"%(nm,nm2,WN[h],100*P,100*Y.mean(),Y.sum(),len(Y),*(100*ratio_range(G,N))))
print("%.0f s"%(time.time()-T0))
