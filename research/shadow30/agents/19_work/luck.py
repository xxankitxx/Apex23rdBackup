import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
H='D:/ApexOptions/research/shadow30/agents/19_work/'
d=pd.read_pickle(H+'all.pkl'); d['setting']=d.setting.astype(str)
K=['ag','idea','setting','book']
P=lambda c:d.set_index(K+['day'])[c].unstack('day')
old,new,ch=P('old_day_pct'),P('new_day_pct').reindex(P('old_day_pct').index),P('changed_trades').reindex(P('old_day_pct').index)
bad=new.isna().any(axis=1); print('rows with blanks:',int(bad.sum()),list(old.index[bad])[:4])
old,new,ch=[x.fillna(0) for x in(old,new,ch)]; M=old.index.to_frame(index=False)
def kind(r):
    if 'control' in r.setting or 'control' in r.idea or r.book in('random_entry','random times') or r.setting in('random yields','third book random_entry'): return 'control'
    if (r.ag=='13' and (r.setting=='0.048' or r.idea[:2]=='Q3')) or (r.ag=='11' and 'plain' in r.setting): return 'reference'
    if (r.ag=='14' and r.idea[:5]=='AUDIT') or (r.ag=='08' and r.idea[0]=='0') or (r.ag=='04' and 'as built' in r.setting) or (r.ag=='06' and r.idea[:10]=='0_existing'): return 'existing'
    return 'idea'
M['kind']=[kind(r) for r in M.itertuples()]
Z=(new-old).values; C=ch.values; M['chg']=C.sum(1); M['chdays']=((C>0)&(np.abs(Z)>1e-6)).sum(1); M['gain']=Z.mean(1); M['blank']=bad.values
M['nochange']=(np.abs(Z)<.0015).all(1)
key=[tuple(np.round(z,1)) for z in Z]; M['dup']=pd.Series(key).duplicated().values&~M.nochange
print(pd.crosstab(M.ag,M.kind,margins=True)); print('no change',int(M.nochange.sum()),'exact copies',int(M.dup.sum())); print(M[M.dup].groupby('ag').size().to_dict())
use=(M.kind.isin(['idea','existing'])&~M.nochange&~M.dup&~M.blank).values
M['use']=use; print('used in the luck check',use.sum(),'of which changed on 10+ days',int((use&(M.chdays>=10)).sum()))
print('ideas (agent+idea+setting ignoring book)',M[M.kind=='idea'].drop_duplicates(['ag','idea','setting']).shape[0])
u=np.flatnonzero(use); c=np.corrcoef(Z[u]); 
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
D=1-c; D=(D+D.T)/2; np.fill_diagonal(D,0); L=linkage(squareform(np.clip(D,0,2),checks=False),'average')
print('groups moving together: corr .9',fcluster(L,.1,'distance').max(),' .7',fcluster(L,.3,'distance').max(),' .5',fcluster(L,.5,'distance').max())
e=np.linalg.eigvalsh(np.corrcoef(Z[u].T-0)) ; e=np.linalg.eigvalsh(np.cov((Z[u]/Z[u].std(1,keepdims=True)).T)); e=e[e>1e-9]; print('spread of settings equals',round(e.sum()**2/(e**2).sum(),1),'separate directions (30 days allow under 29)')
# alpha beyond holding a constant share of the old book, in logs
lo,ln=[np.log(np.clip(1+x.values/100,.02,None))*100 for x in(old,new)]
b=((lo-lo.mean(1,keepdims=True))*(ln-ln.mean(1,keepdims=True))).sum(1)/np.maximum(((lo-lo.mean(1,keepdims=True))**2).sum(1),1e-9); b=np.clip(b,0,1); A=ln-b[:,None]*lo; M['share']=b; M['alpha']=A.mean(1)
M['odd'],M['even']=Z[:,::2].mean(1),Z[:,1::2].mean(1); M['aodd'],M['aeven']=A[:,::2].mean(1),A[:,1::2].mean(1)
M.to_pickle(H+'M.pkl'); np.savez(H+'Z.npz',Z=Z,A=A,C=C,old=old.values,new=new.values,days=np.array(old.columns,dtype=str))
rng=np.random.default_rng(19); days=np.array(old.columns,dtype=str)
def bh(p,q): 
    s=np.sort(p); k=np.flatnonzero(s<=q*np.arange(1,len(p)+1)/len(p)); return s[k[-1]] if len(k) else -1
def ranks(X): 
    from scipy.stats import rankdata
    return np.sign(X)*np.apply_along_axis(rankdata,1,np.abs(X))
def test(X,name,lab,raw=False,NB=60000):
    n=X.shape[1]; m=X.mean(1); s=X.std(1,ddof=1)/np.sqrt(n); s=np.maximum(s,1e-9); t=m/s; 
    mb,mf,rb=[],[],[]; pb=np.zeros(len(X)); pf=np.zeros(len(X)); Xc=((X-m[:,None])/s[:,None]).astype('f4'); rm=np.maximum(np.sqrt((X**2).mean(1)/n),1e-9); tr=m/rm; Xs=(X/rm[:,None]).astype('f4'); sf=s.astype('f4')
    for _ in range(NB//10000):
        W=rng.multinomial(n,[1/n]*n,10000).astype('f4')/n; g=W@Xc.T; mb.append(g.max(1)); pb+=(g>=t[None]).sum(0); rb.append((g*sf).max(1)); del g
        F=rng.choice([-1,1],(10000,n)).astype('f4')/n; g=F@Xs.T; mf.append(g.max(1)); pf+=(g>=tr[None]-1e-4).sum(0); del g
    mb,mf,rb=map(np.concatenate,(mb,mf,rb)); pb=(pb+1)/(NB+1); pf=(pf+1)/(NB+1); i=t.argmax(); 
    eff=lambda x:np.log(.5)/np.log(np.mean([1]) if False else 1-min(.999,(1-__import__('scipy.stats',fromlist=['t']).t.cdf(np.median(x),n-1))))
    print(f"\n[{name}] {len(X)} settings, {n} days. best score {t[i]:.2f} = {' | '.join(map(str,lab.iloc[i][K]))} (gain {m[i]:+.1f}); (sign-flip score {tr.max():.2f}); best by luck: middle {np.median(mb):.2f} (resampled) {np.median(mf):.2f} (sign flip), 95 % {np.percentile(mb,95):.2f} {np.percentile(mf,95):.2f}; chance of as good {np.mean(mb>=t[i]):.3f} / {np.mean(mf>=tr.max()-1e-4):.3f}; like {eff(mb):.0f} / {eff(mf):.0f} independent tries")
    if raw: j=m.argmax(); print(f"   largest plain gain {m[j]:+.1f} = {' | '.join(map(str,lab.iloc[j][K]))}; by luck middle {np.median(rb):.1f}, 95 % {np.percentile(rb,95):.1f}; chance {np.mean(rb>=m[j]):.3f}")
    q=np.maximum(pb,pf); print('   one-setting p<.05:',int((q<.05).sum()),'expected if nothing works about',round(.05*len(X)),'| survivors 10 %:',int((q<=bh(q,.1)).sum()),' 20 %:',int((q<=bh(q,.2)).sum()),'| resampled only',int((pb<=bh(pb,.1)).sum()),'sign only',int((pf<=bh(pf,.1)).sum()))
    r=lab[K+['chg','chdays','gain','share','alpha']].copy(); r['score']=t; r['p']=q; r['pass10']=q<=bh(q,.1); r['pmax']=[max(np.mean(mf>=v-1e-4),np.mean(mb>=w)) for v,w in zip(tr,t)]
    return r.sort_values('score',ascending=False)
if __name__=='__main__':
    U=use; keep=~np.isin(days,['2026-11-17','2026-12-08']); T10=use&(M.chdays>=10).values
    res={}
    for nm,sel,dy in(('all days',T10,np.ones(30,bool)),('without 17 Nov and 8 Dec',T10,keep)):
        lab=M[sel].reset_index(drop=True); X=Z[sel][:,dy]; ok=X.std(1)>1e-9; lab=lab[ok].reset_index(drop=True); X=X[ok]
        r=test(X,'DAY GAIN, '+nm,lab,True); res[nm]=r; print(r.head(12).round(3).to_string())
        r=test(np.clip(X,-10,10),'CAPPED +/-10, '+nm,lab); print(r.head(5).round(3).to_string())
        r=test(ranks(X),'RANKS, '+nm,lab); print(r.head(5).round(3).to_string())
        a=A[sel][:,dy][ok]; r=test(a,'BEYOND TRADING LESS, '+nm,lab); res['a '+nm]=r; print(r.head(12).round(3).to_string())
        r=test(np.clip(a,-10,10),'BEYOND TRADING LESS, CAPPED, '+nm,lab); print(r.head(6).round(3).to_string())
    for nm,dy in(('all days',np.ones(30,bool)),('without 17 Nov and 8 Dec',keep)):
        X=new.values[T10][:,dy]; r=test(X,'DOES THE CHANGED BOOK MAKE MONEY AT ALL, '+nm,M[T10].reset_index(drop=True),True); r['newday']=X.mean(1)[r.index]; res['new '+nm]=r; print(r.head(10).round(3).to_string()); print('changed books with a positive average day',int((X.mean(1)>0).sum()),'of',len(X))
        g=res[nm] if nm in res else None
    lab=M[use].reset_index(drop=True); test(Z[use],'DAY GAIN incl. few changed days',lab,True)
    pd.to_pickle(res,H+'res.pkl')
