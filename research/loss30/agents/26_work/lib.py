import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import sys,time,warnings,numpy as np,pandas as pd; warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingRegressor as GR, HistGradientBoostingClassifier as GC
from sklearn.linear_model import LogisticRegression as LR, Ridge
M=pd.read_pickle('M.pkl'); X=pd.read_pickle('X.pkl'); DAYS=sorted(M.day.unique()); di=M.day.map({d:i for i,d in enumerate(DAYS)}).values
W0=DAYS.index('2026-11-09'); S_WIDE=DAYS.index('2026-11-26'); S_NAR=DAYS.index('2026-11-12')
cost=M.cost.values; t=M.t_in.values; re=M.re.values; side=(M.rr=='CE').values
def weights():
    w=np.ones(len(M))
    for d in range(len(DAYS)):
        for s in (0,1):
            i=np.flatnonzero((di==d)&(side==s)); 
            if len(i): w[i]=1/(np.searchsorted(t[i],t[i]+60,'right')-np.searchsorted(t[i],t[i]-60,'left'))
    return w
W=weights()
X=X.drop(columns=['s.fut_ltp','s.fut_mid']); WIDE=[c for c in X]; NARROW=[c for c in X if c[:2]!='w.']
def target(name,c=None):
    c=cost if c is None else c
    return {'WIN':lambda:(c>0).astype(float),'STRAIGHT':lambda:(M.how.values!='STRAIGHT').astype(float),'SIZE':lambda:np.clip(c,-20,40),'SAME':lambda:M.same.values.astype(float)}[name]()
def wauc(s,y,w):
    o=np.argsort(s,kind='stable'); s,y,w=s[o],y[o],w[o]; P=w*y; N=w*(1-y)
    if P.sum()<=0 or N.sum()<=0: return np.nan
    u,inv=np.unique(s,return_inverse=True); p=np.bincount(inv,P); n=np.bincount(inv,N); return ((np.cumsum(n)-n/2)*p).sum()/(P.sum()*N.sum())
def rng(v,n=4000,seed=1):
    v=np.asarray(v,float); v=v[np.isfinite(v)]; r=np.random.default_rng(seed); m=v[r.integers(0,len(v),(n,len(v)))].mean(1); return round(v.mean(),3),round(np.percentile(m,5),3),round(np.percentile(m,95),3)
def aucs(s,y,rows=None):
    rows=np.isfinite(s)&np.isfinite(y)&~re if rows is None else rows
    return {DAYS[d]:wauc(s[i],y[i],W[i]) for d in np.unique(di[rows]) for i in [np.flatnonzero(rows&(di==d))]}
def money(s,c=None,frac=.1):
    """average result of the top tenth of each day's signals less the day's average, weighted for twins"""
    c=cost if c is None else c; out=[]
    for d in np.unique(di[np.isfinite(s)]):
        i=np.flatnonzero((di==d)&np.isfinite(s)&~re&np.isfinite(c)); o=i[np.argsort(-s[i],kind='stable')]; k=np.cumsum(W[o])<=frac*W[i].sum(); k[0]=True; out.append((np.average(c[o[k]],weights=W[o[k]]),np.average(c[i],weights=W[i])))
    return np.array(out)
base=None
def account(s,cut,days,c=None,keep=None):
    """cut[d]=threshold. one at a time, all-in; ties in the same second: best score. returns day % and the rows taken"""
    c=cost if c is None else c; D={}; T=[]
    for d in days:
        i=np.flatnonzero((di==d)&(s>=cut[d])&~re&(True if keep is None else keep)); i=i[np.lexsort((-s[i],np.floor(t[i])))]; free=-1; m=1.
        for j in i:
            if t[j]<free: continue
            T.append(j); free=tout[j]; m*=1+c[j]/100
        D[DAYS[d]]=(m-1)*100
    return pd.Series(D),np.array(T,int)
tout=M.t_out.values
def shuffled(s,r):
    z=s.copy()
    for d in np.unique(di[np.isfinite(s)]):
        i=np.flatnonzero((di==d)&np.isfinite(s)&~re); z[i]=s[r.permutation(i)]
    return z
def line(D,T,c=None):
    c=cost if c is None else c; v=D.values; n=len(T); return dict(losing_days=int((v<0).sum()),days=len(v),lost=int((c[T]<=0).sum()),trades=n,avg=round(c[T].mean(),2) if n else None,day=round(v.mean(),2),no_best=round((v.sum()-v.max())/(len(v)-1),2))

def fit(A,y,tr,te,model):
    w=W[tr]/np.bincount(di[tr],W[tr],len(DAYS))[di[tr]]; w=w/w.mean(); cl=set(np.unique(y[tr]))<={0.,1.}
    if model=='GB':
        m=(GC if cl else GR)(max_depth=3,max_iter=150,learning_rate=.05,min_samples_leaf=200,early_stopping=False,random_state=0,max_features=.2,max_bins=48).fit(A[tr],y[tr],sample_weight=w)
        f=(lambda a:m.predict_proba(a)[:,1]) if cl else m.predict; return f(A[tr]),f(A[te])
    lo,md,hi=np.nanpercentile(A[tr],[1,50,99],axis=0); lo,md,hi=map(np.nan_to_num,(lo,md,hi)); g=lambda a:np.where(np.isfinite(a),np.clip(a,lo,hi),md); B=g(A[tr]); mu,sd=B.mean(0),B.std(0); sd[~(sd>0)]=1; B=np.nan_to_num((B-mu)/sd); C=np.nan_to_num((g(A[te])-mu)/sd)
    if cl: m=LR(C=.01,max_iter=300).fit(B,y[tr],sample_weight=w); return m.decision_function(B),m.decision_function(C)
    m=Ridge(alpha=3000).fit(B,y[tr],sample_weight=w); return m.predict(B),m.predict(C)
