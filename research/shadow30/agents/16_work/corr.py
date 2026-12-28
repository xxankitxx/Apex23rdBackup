# (e) how many books are effectively independent (description, no rule)
from common import *
T=pd.read_pickle(W+'T30.pkl'); X=T[~T.fam.isin(['ACCOUNT','CONTROL'])]
bd=X.groupby(['day','book']).cost.apply(lambda v:((1+v/100).prod()-1)*100).unstack().reindex(Q.L30)
n=bd.notna().sum(); bd=bd[n[n>=20].index]; Z=bd.fillna(0); Z=(Z-Z.mean())/Z.std()
def neff(Z): e=np.linalg.eigvalsh(np.corrcoef(Z.values.T)); e=e[e>0]; return e.sum()**2/(e**2).sum()
r=np.random.default_rng(0); sh=[neff(pd.DataFrame({c:r.permutation(Z[c].values) for c in Z})) for _ in range(100)]
print('books with 20+ days',Z.shape[1],'effective by day results',round(neff(Z),1),'ceiling if all independent on 30 days',np.round(np.mean(sh),1))
fd=X.groupby(['day','fam']).cost.mean().unstack().reindex(Q.L30); k=fd.notna().sum(); f=fd[k[k>=20].index].fillna(0); f=(f-f.mean())/f.std(); sh=[neff(pd.DataFrame({c:r.permutation(f[c].values) for c in f})) for _ in range(200)]
print('families',f.shape[1],'effective',round(neff(f),1),'ceiling',round(np.mean(sh),1)); c=f.corr(); print(c.round(1).to_string())
# entry copies: same contract, bought within 5 s
b=list(X.book.unique()); S={k:set() for k in b}; N={}
X=X.assign(t5=(X.t_in//5).astype(int),c=X.rr+X.strike.astype(str))
for r_ in X[['book','c','t5']].itertuples(index=False): S[r_.book].add((r_.c,r_.t5))
near=lambda s:s|{(c,t+1) for c,t in s}|{(c,t-1) for c,t in s}
E={k:near(v) for k,v in S.items()}; par={k:k for k in b}
def root(k):
    while par[k]!=k: k=par[k]
    return k
b=[k for k in b if len(S[k])>=5]; cross=[]
for i,p in enumerate(b):
    for q in b[i+1:]:
        o=len(S[p]&E[q])/min(len(S[p]),len(S[q])); 
        if o>=.8 and min(len(S[p]),len(S[q]))/max(len(S[p]),len(S[q]))>=.6: par[root(q)]=root(p)
        if fam(p)!=fam(q) and o>=.4: cross.append((round(o,2),p,q))
g={}
for k in b: g.setdefault(root(k),[]).append(k)
print('entry groups (80% same buys, similar count)',len(g),'of',len(b)); [print(' ',len(v),' '.join(v)) for v in sorted(g.values(),key=len,reverse=True) if len(v)>1]
print('different families sharing 40%+ of buys',sorted(cross,reverse=True)[:25])
