"""December, once. The delivered function against what happened, in ten bins, and against the other ways of giving a chance."""
from f0 import *
import csv,json,sys,importlib.util,hashlib
sys.dont_write_bytecode=True; sys.path.insert(0,"frozen"); import chance_reached as C
fz=dict(l.split()[::-1] for l in open("frozen/frozen.txt") if l.strip().endswith((".py",".js",".csv",".json"))); assert all(hashlib.sha256(open("frozen/"+p,"rb").read()).hexdigest()==h for p,h in fz.items()); print("files unchanged since they were frozen:",list(fz))
sp=importlib.util.spec_from_file_location("reachcard","D:/ApexOptions/apex/engine/reach.py"); RC=importlib.util.module_from_spec(sp); sp.loader.exec_module(RC)
WN=["90 s","5 min","10 min","20 min"]; g=np.random.default_rng(195017)
def rows(kind,part):
    a,d=load(kind,part); lo,hi=(1,40) if kind=="opt" else (3,120); n=len(a); D=np.exp(g.uniform(math.log(lo),math.log(hi),(n,2))); return a,d,D
def reachcard(kind,r,dist,mins,up):
    if kind=="idx": return RC._touch(dist,math.sqrt(r[2]),mins,0.0) if r[2]>0 else np.nan
    dl,gm,th,v=r[10],r[11],r[12],r[13]
    if not np.isfinite(dl+gm+th) or v<=0 or abs(dl)<.02: return np.nan
    drag=abs(th)/abs(dl)*(RC.EXPIRY_THETA_SHARE if r[8] else 1.); x=RC.need_points(dist,dl,gm,up); return RC._touch(x,math.sqrt(v*RC.FUT_OVER_SPOT_VAR),mins,-drag if up else drag)
F={k:rows(k,"fit") for k in ("opt","idx")}; J={k:rows(k,"judge") for k in ("opt","idx")}
out=[];cmp_=[];allrows=[]
for kind,nm in (("opt","option"),("idx","NIFTY")):
    a,d,D=J[kind]; fa,fd,fD=F[kind]; us=4.8 if kind=="opt" else 7.2; cu,cd=(20,24) if kind=="opt" else (9,13); rec=(a[:,16] if kind=="opt" else a[:,5]); s=a[:,0]
    exp=(a[:,8]>0) if kind=="opt" else np.array([x in set(J["opt"][1][J["opt"][0][:,8]>0]) for x in d]); call=(a[:,1]==0) if kind=="opt" else np.zeros(len(a),bool)
    print("\n###",nm,"December moments",len(a),"days",len(set(d)),"of them expiry days",len(set(d[exp])))
    for h in range(4):
        P=[];Y=[];T=[];X=[];R=[];B=[];day=[];ways=[];seg=[]
        fu,fdn=fa[:,cu+h],fa[:,cd+h]; ok=np.isfinite(fu)&np.isfinite(fdn); pts=np.r_[fu[ok],fdn[ok]]; pts.sort(); base=np.r_[fu[ok]>=fD[ok,0],fdn[ok]>=fD[ok,1]].mean()
        for w,c in ((0,cu),(1,cd)):
            m=np.isfinite(a[:,cu+h])&np.isfinite(a[:,cd+h]); i=np.flatnonzero(m); q=D[i,w]
            P.append([C.chance_reached(float(q[j]),float(rec[k]*.7979),float(HM[h]),us)/100 for j,k in enumerate(i)]); Y.append(a[i,c+h]>=q-1e-6); T.append([math.erfc(q[j]/(rec[k]*math.sqrt(HM[h]))/math.sqrt(2)) if rec[k]>0 else 0. for j,k in enumerate(i)])
            X.append(1-np.searchsorted(pts,q,side="left")/len(pts)); R.append([reachcard(kind,a[k],float(q[j]),float(HM[h]),w==0) for j,k in enumerate(i)]); B.append(np.full(len(i),base)); day.append(d[i]); ways.append(np.full(len(i),w)); seg.append(i)
        P,Y,T,X,R,B,day,ways,seg=map(np.concatenate,(P,Y,T,X,R,B,day,ways,seg)); Y=Y.astype(float); ds=sorted(set(day)); e,c_=exp[seg],call[seg]
        S={"all":np.ones(len(P),bool),"up":ways==0,"down":ways==1,"ordinary days":~e,"expiry days":e}
        if kind=="opt": S.update({"calls":c_,"puts":~c_,"calls up":c_&(ways==0),"calls down":c_&(ways==1),"puts up":~c_&(ways==0),"puts down":~c_&(ways==1)})
        for sn,z in S.items():
            dz=[x for x in ds if (z&(day==x)).any()]; N=np.array([(z&(day==x)).sum() for x in dz]); G=np.array([(Y-P)[z&(day==x)].sum() for x in dz]); lo,hi=ratio_range(G,N); bn=np.minimum((P[z]*10).astype(int),9); gaps=[];ns=[]
            for b in range(10):
                q=bn==b
                if not q.any(): continue
                n2=np.array([(day[z][q]==x).sum() for x in dz]); g2=np.array([((Y-P)[z][q])[day[z][q]==x].sum() for x in dz]); l2,h2=ratio_range(g2,n2); pp,yy=P[z][q].mean(),Y[z][q].mean(); gaps.append(yy-pp); ns.append(int(q.sum()))
                out.append([nm,WN[h],sn,"%d-%d"%(10*b,10*b+10),int(q.sum()),int((n2>0).sum()),int(Y[z][q].sum()),round(100*pp,1),round(100*yy,1),round(100*(yy-pp),1),round(100*l2,1),round(100*h2,1)])
            gaps,ns=np.array(gaps),np.array(ns); big=ns>=100
            allrows.append((nm,WN[h],sn,int(z.sum()),len(dz),100*P[z].mean(),100*Y[z].mean(),100*lo,100*hi,100*(abs(gaps)*ns).sum()/ns.sum(),100*abs(gaps).mean(),100*gaps[big][np.argmax(abs(gaps[big]))] if big.any() else np.nan))
        good=np.isfinite(R); L={"this function":(P-Y)**2,"always the same":(B-Y)**2,"points only":(X-Y)**2,"textbook, same 30 minutes":(T-Y)**2,"reach card's formula":(R-Y)**2}
        for k,l in L.items():
            z=good; dd=np.array([(l-L["this function"])[z&(day==x)].mean() for x in ds]); lo,hi=rng_(dd); q=T if k.startswith("text") else R if k.startswith("reach") else P if k.startswith("this") else X if k.startswith("points") else B
            cmp_.append([nm,WN[h],k,int(z.sum()),round(l[z].mean(),5),round(dd.mean(),5),round(lo,5),round(hi,5),int((dd>0).sum()),len(ds),round(100*q[z].mean(),1),round(100*Y[z].mean(),1)])
for r in allrows: print("%-6s %-6s %-14s n %5d days %2d promised %5.1f seen %5.1f gap %+5.1f (%+.1f to %+.1f) | mean gap of ten bins %.1f (unweighted %.1f), widest with 100+ cases %+.1f"%(*r[:7],r[6]-r[5],*r[7:]))
print("\nten bins, all cases"); 
for r in out:
    if r[2]=="all": print(*r[:2],r[3],"n",r[4],"reached",r[6],"promised",r[7],"seen",r[8],"gap",r[9],"(%s to %s)"%(r[10],r[11]))
print("\ncomparison (error, and how much worse than this function, by days)")
for r in cmp_: print("%-6s %-6s %-26s n %d error %.5f worse by %+.5f (%+.5f to %+.5f) on %d of %d days | promised %.1f seen %.1f"%tuple(r))
for fn,hd,rw in (("judge_bins.csv","price,window,part,promised bin,cases,days,reached,promised in 100,seen in 100,gap,low,high",out),("judge_compare.csv","price,window,way,cases,error,worse than this function,low,high,days worse,days,promised,seen",cmp_)):
    with open(fn,"w",newline="",encoding="utf-8") as f: w=csv.writer(f); w.writerow(hd.split(",")); w.writerows(rw)
