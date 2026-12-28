"""Minute-bar version of the two books on 471 earlier sessions of real option bars, and the same version on the taped days (calibration).
Break, trail, lock judged on minute closes, dealt at the next minute's open, 0.51 % a trade. usage: two.py hist|tape"""
import sys,sqlite3,pickle,math,numpy as np,time
MODE=sys.argv[1]; NB=375; COST=.51
N_=lambda x:0.5*(1+math.erf(x/math.sqrt(2)))
def ff(a):
    for m in range(1,NB):
        if not np.isfinite(a[m,3]): a[m]=a[m-1,3]
    return a
def pick(O,Ks,lo,m,d):
    best=None
    for k in Ks:
        a,b=O.get((k,'CE')),O.get((k,'PE'))
        if a is None or b is None or not(a[m,3]>0 and b[m,3]>0): continue
        g=abs(a[m,3]-b[m,3])
        if best is None or g<best[0]: best=(g,k,a[m,3],b[m,3])
    if not best: return None
    _,k0,c,p=best; F=k0+c-p; sd=max(1,(max(c,p)-abs(c-p)/2)*2.5066); r='CE' if d>0 else 'PE'; z=[]
    for k in Ks:
        o=O.get((k,r))
        if o is not None and 20<=o[m,3]<=600: z.append((N_((F-k)*d/sd),k))
    ok=[q for q in z if q[0]>=lo]; q=min(ok) if ok else max(z) if z else None
    return O[(q[1],r)] if q else None
def trade(sp,O,Ks,lo,m,d,trail,flat):
    o=pick(O,Ks,lo,m,d)
    if o is None or not o[m+1,0]>5: return None
    e=o[m+1,0]; b=sp[m,3]*d; pk=e
    for q in range(m+1,flat):
        c=sp[q,3]*d; b=max(b,c); pk=max(pk,o[q,3])
        if b-c>=trail or (pk>=1.18*e and o[q,3]<=.9*pk): break
    x=o[q+1,0]; return (m,d,q+1,100*(x/e-1)-COST,b*d)
def run(sp,O,Ks,lo,zero,ext=0,w=12,trail=12.,trel=0,quiet=0,er=0,hold=0,runaway=0,failed=0,failb=0,fade=0):
    H=np.full(NB,np.nan);L=H.copy();H12=H.copy();L12=H.copy()
    for m in range(11,NB):
        a=0 if w=='day' else max(0,m-w); H[m]=sp[a:m,1].max();L[m]=sp[a:m,2].min(); H12[m]=sp[max(0,m-12):m,1].max();L12[m]=sp[max(0,m-12):m,2].min()
    end=330 if zero else 360; flat=345 if zero else 368; out=[];m=11;rt=sw=fb=hs=lv=None;C=sp[:,3]
    lu=ld=0; prevU=np.zeros(NB,int); prevD=prevU.copy()
    for q in range(11,NB):
        prevU[q],prevD[q]=lu,ld
        if C[q]>H12[q]: lu=q
        if C[q]<L12[q]: ld=q
    while m<end:
        x=C[m]; d=0; ty='FIRST'
        if rt:
            D,l,t,ex=rt; far=(sp[m,1]-l) if D>0 else (l-sp[m,2]); near=(sp[m,2]-l) if D>0 else (l-sp[m,1]); rel=(x-l)*D
            if rel<-3:
                if failed and ex: fb=(D,l,m)
                rt=None
            elif m-t>5: rt=None
            elif ex and near<=2: d=D; ty='RETEST'; lv=l; rt=None
            elif runaway and rel>=runaway: d=D; ty='RUNAWAY'; rt=None
            elif fade and rel>=fade: d=-D; ty='FADE'; rt=None
            else: rt[3]=ex or far>=5; m+=1; continue
        if (failed or failb) and not d and fb:
            if m-fb[2]>5: fb=None
            elif (fb[1]-x)*fb[0]>=(failed or failb): d=-fb[0]; ty='FAILED'; fb=None
        if not d:
            b=1 if x>H[m] else -1 if x<L[m] else 0
            if hold:
                if hs:
                    if (x-hs[1])*hs[0]<=0: hs=None
                    else: b=hs[0]; ty='HOLD'
                if ty!='HOLD':
                    if b: hs=[b,H[m] if b>0 else L[m]]
                    m+=1; continue
            if b and sw and sw[0]==b and (x-sw[1])*b<=0: b=0
            if b and quiet and m-(prevU[m] if b>0 else prevD[m])<quiet: b=0
            if b and ext: rt=[b,H[m] if b>0 else L[m],m,(x-(H[m] if b>0 else L[m]))*b>=5]; m+=1; continue
            if not b: m+=1; continue
            d=b; hs=None
        if er and not zero:
            if m<60: m+=1; continue
            p=np.abs(np.diff(C[m-60:m+1])).sum(); n=C[m]-C[m-60]
            if not(p>0 and abs(n)/p>=er and n*d>0): m+=1; continue
        t=trade(sp,O,Ks,lo,m,d,max(12.,trel*(H[m]-L[m])) if trel else trail,flat)
        if t is None: m+=1; continue
        out.append(t+(ty,)); sw=(d,t[4]); rt=hs=None; fb=(d,lv,t[2]) if failb and ty=='RETEST' else None; m=t[2]
    return out
T='t12';F='first'
S=[('0 base','old',T,{}),('0 base','old',F,{})]
for b in(T,F):
    S+=[('1 wider trail','20 pts',b,dict(trail=20.)),('1 wider trail','30 pts',b,dict(trail=30.)),('1 wider trail','0.6 x range',b,dict(trel=.6))]
    S+=[('2 quiet spell',f'{q} min',b,dict(quiet=q)) for q in(20,40,60)]+[('3 longer range',n,b,dict(w=w)) for n,w in(('30 min',30),('60 min',60),('day','day'))]
S+=[('4 trend hour',str(e),F,dict(er=e)) for e in(.25,.35,.45)]+[('5 hold outside','60 s',F,dict(hold=1))]
S+=[('6 runaway added',f'{e} pts',T,dict(runaway=e)) for e in(10,15,20)]+[('7b failed retest, other side',f'{e} pts',T,dict(failb=e)) for e in(3,6,10)]+[('8 fade the runaway',f'{e} pts',T,dict(fade=e)) for e in(10,15,20)]
def go(day,sp,O,dte,out,ctl):
    ff(sp); O={k:ff(a) for k,a in O.items() if np.isfinite(a[:,3]).sum()>200}; Ks=sorted({k for k,_ in O}); zero=dte==0; lo=.65 if zero else .52 if dte>=3 else .60
    for i,n,b,k in S: out[(i,n,b,day)]=run(sp,O,Ks,lo,zero,**{**dict(ext=5 if b==T else 0),**k})
    r=np.random.default_rng(int(day.replace('-','')))
    for m in r.integers(11,320,15):
        d=int(r.choice([-1,1]))
        for n,t in(('12',12.),('20',20.),('30',30.)):
            z=trade(sp,O,Ks,lo,int(m),d,t,345 if zero else 368)
            if z: ctl.append((day,n,z[3]))
out={};ctl=[];t0=time.time()
if MODE=='hist':
    con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries"))
    days=sorted(d for (d,) in con.execute("select distinct substr(ts,1,10) from bars where kind='opt' and interval='1minute'") if d<'2026-10-17')
    def arr(rows):
        a=np.full((NB,4),np.nan)
        for ts,*v in rows:
            m=int(ts[11:13])*60+int(ts[14:16])-555
            if 0<=m<NB: a[m]=v
        return a
    for day in days:
        sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(day+" 09:15",day+" 15:30")))
        if np.isfinite(sp[:,3]).sum()<300: continue
        O={}
        for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[day],day+" 09:15",day+" 15:30")):
            m=int(ts[11:13])*60+int(ts[14:16])-555
            if 0<=m<NB: O.setdefault((float(k),'CE' if r=='call' else 'PE'),np.full((NB,4),np.nan))[m]=v
        go(day,sp,O,int((np.datetime64(EXP[day])-np.datetime64(day)).astype(int)),out,ctl)
else:
    from sim import B,Day
    for day in B.days():
        if day=='2026-12-03': continue
        s=Day(day); bar=lambda x:(lambda y:np.stack([y[:,0],y.max(1),y.min(1),y[:,-1]],1))(np.where(x[900:900+NB*60]>0,x[900:900+NB*60],np.nan).reshape(NB,60))
        import pandas as pd
        go(day,bar(s.sp),{(k,r):bar(pd.Series(s.D.ltp[j]).where(s.D.ltp[j]>0).ffill().to_numpy()) for (r,k),j in s.opt.items()},s.dte,out,ctl)
pickle.dump((S,out,ctl),open(f'two_{MODE}.pkl','wb')); print(MODE,len({k[3] for k in out}),'days',round(time.time()-t0),'s')
