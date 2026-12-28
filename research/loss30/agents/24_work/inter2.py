"""does a day fact separate WHICH BOOK is good? book-by-kind difference with the day's average over books removed; does it repeat?"""
from lib24 import *; from two import load
r0=np.random.default_rng(5)
def D(M,k,H):
    a,b=M[:,H&(k==1)],M[:,H&(k==0)]; return np.nanmean(a,1)-np.nanmean(b,1)
def sp(a,b): 
    m=np.isfinite(a)&np.isfinite(b); return pd.Series(a[m]).rank().corr(pd.Series(b[m]).rank())
def prep(T,books,ds,clip=60):
    T=T[T.book.isin(books)]; M=(mat(T,ds) if HOW=='day' else T.groupby(['book','day']).cost.mean().unstack().reindex(columns=ds)).reindex(books).clip(-clip,clip).values; M=M-np.nanmean(M,1,keepdims=True); return M-np.nanmean(M,0,keepdims=True)
def test(name,T0,books,ds,A,n=400):
    A=np.array(A); line=[]; MM={t:prep(T0[T0.a>=t],books,ds) for t in (0,900,2700)}
    for f in FACTS:
        M=MM[0 if KNOWN[f]<900 else KNOWN[f]]
        k=X.loc[ds][f+'k'].values.astype(float).copy(); k=np.where(np.isnan(k),np.nan,(k>=1).astype(float)) if f!='T' else np.where(np.isnan(k),np.nan,(k==1).astype(float)); ok=np.isfinite(k)
        x=sp(D(M,k,A&ok),D(M,k,~A&ok)); s=[]
        for _ in range(n):
            q=k.copy()
            for H in (A&ok,~A&ok): q[H]=r0.permutation(k[H])
            s.append(sp(D(M,q,A&ok),D(M,q,~A&ok)))
        line.append(f'{f} {x:+.2f} (chance as good {100*np.mean(np.array(s)>=x):.0f}%)')
    print(name,M.shape,' | '.join(line),flush=True)

Gs=pickle.load(open('groups.pkl','rb')); T,ds=load('live'); rep=[g[0] for g in Gs]; n30=T[T.day.isin(L.L30)].groupby('book').day.nunique(); H,hd=load('hist'); bk=sorted(H.book.unique()); dd=list(L.E16)+list(L.L30)
R1=[b for b in rep if n30.get(b,0)>=15]; nE=T[T.day.isin(L.E16)].groupby('book').day.nunique(); R2=[b for b in R1 if nE.get(b,0)>=6]; cm=dict([('leader','c20_9y'),('t28_gap_normal','t28_gap')]); H2=H.replace({'book':cm}); bk2=[b for b in sorted(H2.book.unique()) if (T.book==b).any()]; al=list(hd)+dd; Z=pd.concat([H2[H2.book.isin(bk2)],T[T.book.isin(bk2)]])
print('only trades bought after the fact is known')
for HOW in ('day','trade'):
    print('measure:',HOW,flush=True)
    test('30 days odd/even',T,R1,L.L30,[i%2==0 for i in range(30)]); test('early16 / 30 days',T,R2,dd,[d in L.E16 for d in dd]); test('2y odd/even',H,bk,hd,[i%2==0 for i in range(len(hd))]); test('2y halves',H,bk,hd,[i<len(hd)//2 for i in range(len(hd))]); test('2y / 46 live days',Z,bk2,al,[d in set(hd) for d in al])
