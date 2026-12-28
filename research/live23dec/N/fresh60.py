"""ONE final test, written before any result (23 Dec, 21:10). The 60-minute model of learn_long.py, unchanged: same 30 readings, same
settings, trained once on every session up to 16 Oct 2026, same top-5 % threshold, one position at a time, stop 30 %, cost 0.51 %.
JUDGED on sessions it never saw: 19 Oct to 23 Dec 2026, from the recordings (true seconds put into minute bars; volume = change in
traded quantity). CHECK FIRST: on the days that have both, recording readings and database readings must agree (correlation and same picks).
PASS needs all three: mean above zero, range from resampled days above zero, and better than at least 95 % of coin-toss accounts that buy
the same number of times on the same days. Anything less = not a rule. No second version will be tried on these sessions."""
import numpy as np,glob,os,json,sys,warnings; warnings.simplefilter("ignore")
sys.argv=["x","60"]; src=open("learn_long.py",encoding="utf-8").read(); src=src.replace("if d<'2026-10-17'","")
head,rest=src.split("X=[];Y=[];M=[];prev=None\n"); body=rest.split("X=np.array(X,float)")[0]
head=head.replace('src=open("orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src)','og=open("orb_grid.py",encoding="utf-8").read().split("RULES=")[0].replace(" if d<\'2026-10-17\'","") ; exec(og)')
exec(head); sys.stdout.flush()
loop,feat=body.split("    c=sp[:,3]; lr="); feat="    c=sp[:,3]; lr="+feat
def build(ds,load):
    g=dict(globals()); g.update(X=[],Y=[],M=[],prev=None,days=ds,load=load)
    exec("for d in days:\n    q_=load(d)\n    if q_ is None: prev=None; continue\n    sp,O,EXPd,vxd=q_\n    EXP=dict(EXP); EXP[d]=EXPd; vix=dict(vix); vix[d]=vxd\n"+feat,g)
    return np.array(g["X"],float),np.array(g["Y"]),np.array([m[0] for m in g["M"]]),np.array([m[1] for m in g["M"]]),np.array([m[2] for m in g["M"]])
def load_db(d):
    if d not in EXP: return None
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: return None
    ff(sp); O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c,v,oi from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((k,r),np.full((NB,6),np.nan))[m]=v
    return sp,{k:ff6(a) for k,a in O.items() if np.isfinite(a[:,3]).sum()>200},EXP[d],vix.get(d,{})
R="D:/ApexOptions/research/"
def carry(x):
    x=np.asarray(x,float).copy(); i=np.where(np.isfinite(x),np.arange(len(x)),0); np.maximum.accumulate(i,out=i); return x[i]
def mb(x):
    q=carry(x)[:NB*60].reshape(NB,60); return np.stack([q[:,0],np.nanmax(q,1),np.nanmin(q,1),q[:,-1]],1)
def load_tape(d):
    z=np.load(R+f"itm5dec/out/opt_{d}.npz",allow_pickle=True); s=R+f"reprice7dec/out/spot_{d}.npz"
    if not os.path.exists(s): return None
    sp=mb(np.load(s)["spot"]); 
    if np.isfinite(sp[:,3]).sum()<300: return None
    b=np.flatnonzero(np.isfinite(sp[:,3]))[0]; sp[:b]=sp[b,0]; O={}
    L,Q,I=z["ltp"],z["ttq"],z["oi"]
    for j,k in enumerate(z["K"]):
        for c,r in ((0,"call"),(1,"put")):
            if np.isfinite(L[:,j,c]).sum()<12000: continue
            p=mb(L[:,j,c]); qv=carry(Q[:,j,c]); qv=np.nan_to_num(qv); e=qv[59:NB*60:60]; v=np.maximum(np.diff(np.r_[0,e]),0); oi=carry(I[:,j,c])[59:NB*60:60]
            O[(float(k),r)]=ff6(np.column_stack([p,v,oi]))
    vx={}; t0=float(z["t_open"]); t0=t0/1e9 if t0>1e12 else t0
    for ln in (l for p in sorted(glob.glob(f"vix/{d}*.txt")) for l in open(p,encoding="utf-8")):
        try: r=json.loads(ln); m=int((r["t"]/1e9-t0)//60)
        except Exception: continue
        if 0<=m<NB: vx[m]=float(r["d"])
    last=None
    for m in range(NB):
        if m in vx: last=vx[m]
        elif last is not None: vx[m]=last
    return sp,O,str(z["expiry"]),vx
tapes=[os.path.basename(p)[4:14] for p in sorted(glob.glob(R+"itm5dec/out/opt_2*.npz"))]; tapes=[d for d in tapes if '2026-10-19'<=d<='2026-12-23']
z=np.load("learn_set_60.npz"); g=G(max_depth=3,max_iter=200,learning_rate=.03,min_samples_leaf=400,l2_regularization=10,early_stopping=False,random_state=0).fit(z["X"],z["Y"]); th=np.quantile(g.predict(z["X"]),.95)
def take(P,D,T,XT):
    tr=[];day=None
    for i in np.lexsort((-P,T,D)):
        if D[i]!=day: day,free=D[i],0
        if T[i]>free and P[i]>=th: tr.append(i); free=XT[i]
    return np.array(tr,int)
print("rebuild check on the last training month: ",end="")
tx=[d for d in days if '2026-10-01'<=d<='2026-10-16']; A=build(tx,load_db); w=z["D"]>='2026-10-01'; print("rows",len(A[1]),"saved",w.sum(),"outcomes equal",len(A[1])==w.sum() and np.allclose(A[1],z["Y"][w]))
tp=build(tapes,load_tape); both=[d for d in tapes if d in EXP and d in days]; db=build(both,load_db)
ka={(a,b,x[-1]):i for i,(a,b,x) in enumerate(zip(tp[2],tp[3],tp[0]))}; pr=[(ka[(a,b,x[-1])],i) for i,(a,b,x) in enumerate(zip(db[2],db[3],db[0])) if (a,b,x[-1]) in ka]
i,j=map(np.array,zip(*pr)); cc=[np.corrcoef(*[v[np.isfinite(tp[0][i,f])&np.isfinite(db[0][j,f])] for v in (tp[0][i,f],db[0][j,f])])[0,1] for f in range(30)]
Pt,Pd=g.predict(tp[0]),g.predict(db[0]); print("both sources: days",len(both),"rows",len(i),"| reading correlations",[round(float(v),2) for v in cc],"| forecast corr %.2f, outcome corr %.2f"%(np.corrcoef(Pt[i],Pd[j])[0,1],np.corrcoef(tp[1][i],db[1][j])[0,1]))
def show(nm,S,P):
    X_,y,D_,T_,XT_=S; tr=take(P,D_,T_,XT_); ds=sorted(set(D_)); rg=np.random.default_rng(3)
    if not len(tr): print(nm,"no trades"); return
    s=np.array([y[tr][D_[tr]==d].sum() for d in ds]); n=np.array([(D_[tr]==d).sum() for d in ds]); b=rg.integers(0,len(ds),(8000,len(ds))); q=s[b].sum(1)/np.maximum(n[b].sum(1),1)
    pool={d:y[D_==d] for d in ds}; co=np.array([np.mean(np.concatenate([rg.choice(pool[d],k) for d,k in zip(ds,n) if k])) for _ in range(8000)])
    print(nm,"| days",len(ds),"with trades",(n>0).sum(),"| trades",len(tr),"lost",(y[tr]<0).sum(),"| losing days",(s<0).sum(),"| mean %+.2f (%+.2f to %+.2f)"%(y[tr].mean(),*np.percentile(q,[2.5,97.5])),"| coin toss %+.2f, beaten by the rule %.3f"%(co.mean(),(co<y[tr].mean()).mean()),"| best trade %+.1f"%y[tr].max(),"| rank corr %.4f"%np.corrcoef(np.argsort(np.argsort(P)),np.argsort(np.argsort(y)))[0,1])
show("JUDGED, recordings 19 Oct to 23 Dec",tp,Pt); show("same rule, database days only (record)",db,Pd)
