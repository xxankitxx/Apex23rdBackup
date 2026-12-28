import sys,os,sqlite3,time,math,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='D:/ApexOptions/research/loss30/agents/18_work/y/'; os.makedirs(W,exist_ok=True); t0=time.time(); NB=375
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries"))
days=sorted(d for (d,) in con.execute("select distinct substr(ts,1,10) from bars where kind='opt' and interval='1minute'") if d<'2026-10-17')
cd=lambda x:.5*(1+math.erf(x/2**.5))
def iv(p,f,k,T,c):
    if not(p>0 and f>0): return np.nan
    lo,hi=.01,3.
    for _ in range(16):
        s=(lo+hi)/2; v=s*T**.5; d=math.log(f/k)/v+v/2; x=f*cd(d)-k*cd(d-v)-(0 if c else f-k); lo,hi=(s,hi) if x<p else (lo,s)
    return s*100 if .011<s<2.99 else np.nan
def fl(rows):
    a=np.full((NB,4),np.nan)
    for ts,*v in rows:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: a[m]=v
    for m in range(1,NB):
        if not np.isfinite(a[m,3]): a[m]=a[m-1,3]
    return a
def one(d):
    sp=fl(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: return []
    O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],d+" 09:15",d+" 15:30")): O.setdefault((int(k),r),[]).append((ts,*v))
    O={k:fl(v) for k,v in O.items() if len(v)>200}; S=sp[:,3]; R=[]; ex=EXP[d]==d; dd=(pd.Timestamp(EXP[d])-pd.Timestamp(d)).days
    Pk=sorted({k for k,r in O if (k,'call') in O and (k,'put') in O}); P={k:O[k,'call'][:,3]-O[k,'put'][:,3]+k for k in Pk}
    for m in range(16,340):
        hi,lo=sp[m-12:m,1].max(),sp[m-12:m,2].min(); br=1 if S[m]>hi and not S[m-1]>sp[m-13:m-1,1].max() else -1 if S[m]<lo and not S[m-1]<sp[m-13:m-1,2].min() else 0
        g=m%5==0
        if not g and not br: continue
        K=int(round(S[m]/50)*50); near=[k for k in Pk if abs(k-K)<=150]
        if len(near)<2: continue
        w=slice(m-10,m); fa=np.median([P[k][m-10:m+1] for k in near],0)
        for sd,r in ((1,'call'),(-1,'put')):
            if not g and sd!=br: continue
            o=O.get((K,r))
            if o is None or not o[m,3]>5 or not o[m+2,0]>5: continue
            c=o[:,3]; p=c[m]; e=o[m+2,0]; q=dict(day=d,m=m,exp=ex,side=sd,grid=g,brk=br==sd,H10=(o[min(m+12,374),0]/e-1)*100-.51,H30=(o[min(m+32,374),0]/e-1)*100-.51,run1=(p/c[m-1]-1)*100,run5=(p/c[m-5]-1)*100,avg10=(p/c[w].mean()-1)*100)
            T=lambda t:(dd*1440+376-t)/525600; q['ivjump']=iv(p,fa[-1],K,T(m),sd>0)-iv(c[m-5],fa[5],K,T(m-5),sd>0)
            q['lead']=sd*((fa[-1]-S[m])-np.median(fa[:-1]-S[w]))/p*100
            if K in P:
                x=P[K][m-10:m+1]-np.median([P[k][m-10:m+1] for k in near if k!=K],0); q['local']=sd*(x[-1]-np.median(x[:-1]))/p*100
            a,b=O.get((K-50,r)),O.get((K+50,r))
            if a is not None and b is not None:
                x=c[m-10:m+1]-(a[m-10:m+1,3]+b[m-10:m+1,3])/2; q['smile']=(x[-1]-np.median(x[:-1]))/p*100; q['unexp']=((p-c[m-1])-(b[m,3]-a[m,3])/-100*(S[m]-S[m-1])*(1))/p*100
            R.append(q)
    return R
n=int(sys.argv[1]); A=[]
for d in days[n::4]:
    if time.time()-t0>225: print('CUT at',d); break
    A+=one(d)
X=pd.DataFrame(A); f=X.select_dtypes('float64').columns; X[f]=X[f].astype('float32'); X.to_pickle(W+f'{n}.pkl'); print(len(X),X.day.nunique(),round(time.time()-t0)); print(X.describe().T.round(2).to_string())
