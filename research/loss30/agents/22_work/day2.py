from lib import *
import csv
T,D=pickle.load(open('two.pkl','rb')); X=pd.DataFrame(D).sort_index(); X=X[X.index<'2026-10-17'].fillna(0); N=len(X); rng=np.random.default_rng(5); print(N,'days',X.index[0],X.index[-1]); print((X.mean().round(2)).to_dict())
rows=[]
exec(open('day.py').read().split("def stay")[1].split("odd=")[0].join(['def stay','']))
def pairday(d,q): 
    free=-1;m=1.
    for a,z,s,c in sorted(q): 
        if a>=free: m*=1+c/100; free=z
    return (m-1)*100
Q={}
for b in PAIR:
    for d,a,z,s,c in T[b]: Q.setdefault(d,[]).append((a,z,s,c))
P=np.array([pairday(d,Q.get(d,[])) for d in X.index]); print('pair',P.mean().round(2),boot(P),'losing days',(P<0).sum())
def ev(o): h=N//2; return dict(day=o.mean().round(2),odd=o[::2].mean().round(2),even=o[1::2].mean().round(2),first=o[:h].mean().round(2),second=o[h:].mean().round(2),losing=int((o<0).sum()))
for sn,pool in(('a FOUR',FOUR),('c ALL',list(X.columns))):
    R=X[pool].values; A=np.ones(R.shape,bool); U=R.mean(1); print('\n',sn,pool,'coin toss',ev(U))
    def probs(k,R):
        A=np.ones(R.shape,bool)
        if k=='1 HEDGE': return adahedge(R,A)
        if k=='3 FIXED SHARE': return fixedshare(R,A)
        c=thompson(R,A,rng,200)[:,:,0]; return np.stack([(c==j).mean(0) for j in range(R.shape[1])],1)
    for k in('1 HEDGE','2 THOMPSON','3 FIXED SHARE'):
        W=probs(k,R); z=(W*R).sum(1); s=[]
        for _ in range(100): q=rng.permutation(N); s.append((probs(k,R[q])*R[q]).sum(1).mean())
        print(k,ev(z),'| on the pair',(z-P).mean().round(2),boot(z-P),'| on coin toss',(z-U).mean().round(2),boot(z-U),'| shuffled',np.mean(s).round(2),np.percentile(s,[5,95]).round(2),'as good',np.mean(np.array(s)>=z.mean()),'| money',{pool[j]:int(100*W[:,j].mean()) for j in np.argsort(-W.mean(0))[:4]})
        rows+=[(k,sn+' two years',d,round(P[i],3),round(z[i],3)) for i,d in enumerate(X.index)]
C=['apex_edge']+[c for c in X.columns if c!='apex_edge']; R=X[C].values; A=np.ones(R.shape,bool)
for th in(1.,1.64,2.33):
    h=stay(R,A,th); o=R[np.arange(N),h]; print('8 STAY',th,ev(o),'on apex',(o-R[:,0]).mean().round(2),boot(o-R[:,0]),'moves',[(X.index[i],C[h[i]]) for i in range(N) if i and h[i]!=h[i-1]][:8])
    rows+=[('8 STAY UNLESS PROVEN',f't{th} two years',d,round(R[i,0],3),round(o[i],3)) for i,d in enumerate(X.index)]
pd.DataFrame(rows,columns='idea setting day old_day_pct new_day_pct'.split()).to_csv('rules_day2.csv',index=False)
from scipy.stats import spearmanr
R=X.values
for back in(1,5,20,60): 
    v=[spearmanr(R[i-back:i].mean(0),R[i])[0] for i in range(back,N)]; print('rank carry',back,np.nanmean(v).round(3),boot(np.nan_to_num(v)))
