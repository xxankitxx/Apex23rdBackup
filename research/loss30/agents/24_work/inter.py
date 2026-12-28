"""does a day fact separate WHICH BOOK is good? book-by-kind difference with the day's average over books removed; does it repeat?"""
from lib24 import *; from two import load
r0=np.random.default_rng(5)
def D(M,k,H):
    a,b=M[:,H&(k==1)],M[:,H&(k==0)]; return np.nanmean(a,1)-np.nanmean(b,1)
def sp(a,b): 
    m=np.isfinite(a)&np.isfinite(b); return pd.Series(a[m]).rank().corr(pd.Series(b[m]).rank())
def prep(T,books,ds,clip=60):
    M=mat(T[T.book.isin(books)],ds).reindex(books).clip(-clip,clip).values; M=M-np.nanmean(M,1,keepdims=True); return M-np.nanmean(M,0,keepdims=True)
def test(name,M,ds,A,n=1000):
    A=np.array(A); line=[]
    for f in FACTS:
        k=X.loc[ds][f+'k'].values.astype(float).copy(); k=np.where(np.isnan(k),np.nan,(k>=1).astype(float)) if f!='T' else np.where(np.isnan(k),np.nan,(k==1).astype(float)); ok=np.isfinite(k)
        x=sp(D(M,k,A&ok),D(M,k,~A&ok)); s=[]
        for _ in range(n):
            q=k.copy()
            for H in (A&ok,~A&ok): q[H]=r0.permutation(k[H])
            s.append(sp(D(M,q,A&ok),D(M,q,~A&ok)))
        line.append(f'{f} {x:+.2f} (chance as good {100*np.mean(np.array(s)>=x):.0f}%)')
    print(name,M.shape,' | '.join(line),flush=True)
Gs=pickle.load(open('groups.pkl','rb')); T,ds=load('live'); rep=[g[0] for g in Gs]; n30=T[T.day.isin(L.L30)].groupby('book').day.nunique()
R1=[b for b in rep if n30.get(b,0)>=15]; test('30 days odd/even',prep(T,R1,L.L30),L.L30,[i%2==0 for i in range(30)])
nE=T[T.day.isin(L.E16)].groupby('book').day.nunique(); R2=[b for b in R1 if nE.get(b,0)>=6]; dd=list(L.E16)+list(L.L30); test('early16 / 30 days',prep(T,R2,dd),dd,[d in L.E16 for d in dd])
H,hd=load('hist'); bk=sorted(H.book.unique()); M=prep(H,bk,hd)
test('2y odd/even',M,hd,[i%2==0 for i in range(len(hd))]); test('2y halves',M,hd,[i<len(hd)//2 for i in range(len(hd))])
# two years against live for shared books
cm=[('leader','c20_9y'),('t28_gap_normal','t28_gap'),('fade20','orbfade')][:2]; sh=[b for b in bk if (T.book==b).any()]; H2=H.replace({'book':dict(cm)}); bk2=sorted(set(sh+[b for _,b in cm])); al=list(hd)+dd; Z=pd.concat([H2[H2.book.isin(bk2)],T[T.book.isin(bk2)]]); test('2y / 46 live days, shared books',prep(Z,bk2,al),al,[d in set(hd) for d in al])
# the size of each book's difference over two years, raw day results
print('\n2y: average day result by kind, 0 | 1, and 90 % range of the difference'); M0=mat(H,hd).reindex(bk)
for f in FACTS:
    k=X.loc[hd][f+'k'].values.astype(float); o=[]
    for b in bk:
        v=M0.loc[b].values; a,c=v[(k==0)&np.isfinite(v)],v[(k>=1)&np.isfinite(v)]
        if len(a)<20 or len(c)<20: continue
        q=c[r0.integers(0,len(c),(3000,len(c)))].mean(1)-a[r0.integers(0,len(a),(3000,len(a)))].mean(1); lo,hi=np.percentile(q,[5,95]); o.append(f"{b} {a.mean():+.1f}|{c.mean():+.1f}{'*' if lo>0 or hi<0 else ''}")
    print(f,'; '.join(o))
# trade level, trend so far
H=tag(H); H['U']=np.where(H.eff>=.7,2,np.where(H.eff>=.5,1,0)); H['W']=(H.rs>=1).astype(int)
for c in ('U','W'): print(H.groupby(['book',c]).cost.agg(['size',lambda v:(v<=0).mean(),'mean']).round(2).unstack().to_string())
print(H.assign(wd=H.withday>0).groupby(['book',H.eff>=.5,'wd']).cost.agg(['size','mean']).round(2).unstack([1,2]).to_string())
