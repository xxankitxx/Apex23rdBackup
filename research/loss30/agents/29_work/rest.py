from lib29 import *
M,Z=load(); M=pd.read_pickle(H+'M30b.pkl'); z,o,n=Z['z'],Z['o'],Z['n']; days=Z['days'].astype(str); keep=~np.isin(days,OUT); b,al=share(o,n)
M.loc[(M.ag=='03')&M.idea.str.startswith('1 best'),'use']=False   # chosen as the best parts of a scan
u=(M.use&(M.chdays>=10)).values; I=pd.read_pickle(H+'Ei.pkl'); E=np.load(H+'E.npz')['E'].astype(float); lE=pd.read_pickle(H+'E.pkl')
from scipy.stats import spearmanr
def pick(nm,X,lab,new=None):
    a,bb=X[:,::2].mean(1),X[:,1::2].mean(1); print(f'\nPICK {nm}: {len(X)} settings; rank agreement odd/even {spearmanr(a,bb)[0]:.2f}; all settings average {X.mean():+.2f}')
    rng=np.random.default_rng(1)
    for f in(.01,.05,.10):
        k=max(1,int(round(f*len(X)))); q=[]
        for p,c,t in((a,bb,'odd->even'),(bb,a,'even->odd')):
            i=np.argsort(-p)[:k]; q.append((p[i].mean(),c[i].mean(),np.median(c[i]),(c[i]>0).mean(),c.mean(),(c>0).mean(),(new[i].mean() if new is not None else np.nan)))
        both=len(set(np.argsort(-a)[:k])&set(np.argsort(-bb)[:k])); q=np.array(q)
        print(f'  best {f:.0%} ({k}): promised {q[:,0].mean():+.2f} -> got {q[0,1]:+.2f} / {q[1,1]:+.2f} (typical pick {q[0,2]:+.2f} / {q[1,2]:+.2f}; still positive {q[0,3]:.0%} / {q[1,3]:.0%}; any setting {q[:,4].mean():+.2f}, {q[:,5].mean():.0%}) kept {q[:,1].sum()/q[:,0].sum():.0%}; in the best {f:.0%} of both halves {both} (by chance {k*k/len(X):.1f})')
lab=M[u]; pick('day gain',z[u],lab); calm=u&(M.old>-2).values; pick('day gain, books not losing over 2 a day',z[calm],M[calm]); pick('changed book own day',n[u],lab); pick('changed book own day, calm',n[calm],M[calm]); pick('refusals beyond a blind drop',E,lE); pick('refusals beyond blind, calm',E[(lE.old>-2).values],lE); pick('beyond a constant share',al[u],lab)
pick('day gain no3',z[u][:,keep],lab); pick('changed own day no3',n[u][:,keep],lab)
# who stays top 10 % in both for refusals
a,bb=E[:,::2].mean(1),E[:,1::2].mean(1); k=len(E)//10; s=set(np.argsort(-a)[:k])&set(np.argsort(-bb)[:k]); print(lE.iloc[list(s)].assign(odd=a[list(s)],even=bb[list(s)]).sort_values('better',ascending=False).drop(columns=['err']).round(2).head(20).to_string())
# combined with last night
W='D:/ApexOptions/research/shadow30/agents/19_work/'; m0=pd.read_pickle(W+'M.pkl'); q0=np.load(W+'Z.npz',allow_pickle=True); assert list(q0['days'].astype(str))==list(days); u0=(m0.use&(m0.chdays>=10)).values; m0['ag']='N'+m0.ag; m0['old']=q0['old'].mean(1); m0['new']=q0['new'].mean(1)
LB=pd.concat([lab[K+['chg','chdays','old','new','gain']],m0[u0][K+['chg','chdays','old','new','gain']]],ignore_index=True)
from scipy.cluster.hierarchy import linkage
for nm,k in(('all',np.ones(30,bool)),('no3',keep)):
    ZB=np.vstack([z[u],q0['Z'][u0]])[:,k]; NB_=np.vstack([n[u],q0['new'][u0]])[:,k]
    r=test(ZB,'BOTH NIGHTS GAIN '+nm,LB); print('   pass',int(r.pass10.sum()),'old loses >5',int((r[r.pass10].old<-5).sum()),'new still neg',int((r[r.pass10].new<0).sum()))
    r=test(NB_,'BOTH NIGHTS MAKES MONEY '+nm,LB); print(r.head(8).round(3).to_string())
    c=(LB.old>-2).values; r=test(ZB[c],'BOTH NIGHTS GAIN calm '+nm,LB[c]); print(r.head(6).round(3).to_string())
pick('both nights gain',np.vstack([z[u],q0['Z'][u0]]),LB); pick('both nights own day',np.vstack([n[u],q0['new'][u0]]),LB)
print('exact same rows both nights',len({tuple(np.round(x,1)) for x in z[u]}&{tuple(np.round(x,1)) for x in q0['Z'][u0]}))
