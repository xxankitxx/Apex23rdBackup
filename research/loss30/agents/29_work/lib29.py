import sys; sys.path[:0]=['D:/ApexOptions/research/loss30/agents/29_work','D:/ApexOptions/research/loss30','D:/ApexOptions/research/shadow30']
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore'); pd.set_option('display.width',260); pd.set_option('display.max_colwidth',46)
from scipy.stats import t as TD
H='D:/ApexOptions/research/loss30/agents/29_work/'; K=['ag','idea','setting','book']; OUT=['2026-11-17','2026-12-01','2026-12-08']
def bh(p,q): s=np.sort(p); k=np.flatnonzero(s<=q*np.arange(1,len(p)+1)/len(p)); return s[k[-1]] if len(k) else -1
def test(X,name,lab,NB=40000,B=4000,seed=29,extra=None,quiet=False):
    X=np.asarray(X,float); ok=X.std(1)>1e-9; X=X[ok]; lab=lab[ok].reset_index(drop=True); n=X.shape[1]; m=X.mean(1); s=np.maximum(X.std(1,ddof=1)/np.sqrt(n),1e-9); t=m/s; rm=np.maximum(np.sqrt((X**2).mean(1)/n),1e-9); tr=m/rm
    Xc=((X-m[:,None])/s[:,None]).astype('f4').T; Xs=(X/rm[:,None]).astype('f4').T; rng=np.random.default_rng(seed); mb,mf=[],[]; pb=np.zeros(len(X)); pf=np.zeros(len(X)); T=t.astype('f4');TR=tr.astype('f4')-1e-4
    for _ in range(NB//B):
        g=(rng.multinomial(n,[1/n]*n,B).astype('f4')/n)@Xc; mb.append(g.max(1)); pb+=(g>=T).sum(0)
        g=(rng.choice(np.array([-1,1],'f4'),(B,n))/n)@Xs; mf.append(g.max(1)); pf+=(g>=TR).sum(0)
    del g; mb,mf=np.concatenate(mb),np.concatenate(mf); pb=(pb+1)/(NB+1); pf=(pf+1)/(NB+1); q=np.maximum(pb,pf); i=t.argmax(); eff=lambda x:np.log(.5)/np.log(1-max(1e-9,1-TD.cdf(np.median(x),n-1)))
    # honest ruler for the resampled score: the same score is recomputed inside each draw (studentised), 8000 draws
    ms=[]
    for _ in range(4):
        W=rng.multinomial(n,[1/n]*n,1000).astype('f4')/n; a=W@Xc; v=W@(Xc*Xc)-a*a; ms.append((a/np.sqrt(np.maximum(v,1e-3)/(n-1))).max(1) if False else np.where(v>.2*n*(n-1)/n,a/np.sqrt(np.maximum(v,1e-6)/(n-1)),-9).max(1)); del W,a,v
    ms=np.concatenate(ms); L=lab.copy(); L['score']=t; L['p']=q; L['avg']=m; L['pass10']=q<=bh(q,.1); L['pmax']=[max((mb>=a).mean(),(mf>=b-1e-4).mean()) for a,b in zip(t,tr)]
    if not quiet:
        print(f"\n[{name}] {len(X)} settings {n} days | best {t[i]:.2f} {' | '.join(map(str,lab.loc[i,K]))} avg {m[i]:+.2f} | best by luck mid {np.median(mb):.2f}/{np.median(mf):.2f} 95% {np.percentile(mb,95):.2f}/{np.percentile(mf,95):.2f} (recomputed-in-draw mid {np.median(ms):.2f} 95% {np.percentile(ms,95):.2f}) | luck as good {(mb>=t[i]).mean():.4f}/{(mf>=tr.max()-1e-4).mean():.4f}/{(ms>=t[i]).mean():.3f} | like {eff(mb):.0f}/{eff(mf):.0f} separate tries")
        print(f"    single p<.05: {(q<.05).sum()} (by luck about {.05*len(q):.0f}) | pass 10 % limit {L.pass10.sum()} | pass whole-family 5 %: {(L.pmax<.05).sum()} | below: average {m.mean():+.2f}, share positive {np.mean(m>0):.0%}")
    return L.sort_values('score',ascending=False)
def share(o,n):
    lo,ln=[np.log(np.clip(1+x/100,.02,None))*100 for x in(o,n)]; b=((lo-lo.mean(1,keepdims=True))*(ln-ln.mean(1,keepdims=True))).sum(1)/np.maximum(((lo-lo.mean(1,keepdims=True))**2).sum(1),1e-9); b=np.clip(b,0,1); return b,ln-b[:,None]*lo
def load(tag='l30'):
    M=pd.read_pickle(H+f'M_{tag}.pkl'); z=np.load(H+f'Z_{tag}.npz',allow_pickle=True); Z={k:(z[k].astype(float) if k!='days' and k!='p' else z[k]) for k in z.files}
    if tag=='l30':
        D=pd.read_pickle(H+'daily.pkl').reindex(columns=Z['days']); fix=M.index[(M.days_given<30)&M.book.isin(D.index)]
        for i in fix:
            v=np.nan_to_num(D.loc[M.book[i]].values.astype(float)); g=~Z['p'][i]; Z['o'][i,g]=v[g]; Z['n'][i,g]=v[g]
        pr=np.flatnonzero((M.ag=='21')&(M.idea=='C1 average trade'))[0]
        for i in np.flatnonzero(M.noold): Z['o'][i]=Z['o'][pr]; Z['z'][i]=Z['n'][i]-Z['o'][i]; M.loc[i,'blank']=False; M.loc[i,'chdays']=(np.abs(Z['z'][i])>1e-3).sum(); M.loc[i,'use']=M.kind[i]=='idea'
        M['old'],M['new'],M['gain']=Z['o'].mean(1),Z['n'].mean(1),Z['z'].mean(1)
    return M,Z
