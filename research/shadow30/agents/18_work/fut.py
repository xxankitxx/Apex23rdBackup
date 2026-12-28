from lib import *
T=pd.read_pickle('T.pkl'); z=T[T.book=='futures_only'].copy(); st=np.full(len(z),np.nan)
for n,r in enumerate(z.itertuples()):
    s=B.day(r.day).spot; a=s[max(0,r.i-1800)]; st[n]=(s[r.i]-a)*r.dir if a>0 and r.i-1800>=900 else np.nan
z['st']=st; print('corr raw trend with spot move, unsigned:',np.corrcoef(z.tr30[z.tr30.notna()&z.st.notna()],(z.st*z.dir)[z.tr30.notna()&z.st.notna()])[0,1]); z['tw']=z.tr30
print(z[['st','tw']].corr()); 
for nm,ds in (('30',L30),('early',E16)):
    q=z[z.day.isin(ds)]; print(nm,'missing recorded',q.tw.isna().sum(),'missing spot',q.st.isna().sum()); 
    print('  recorded',one(q[q.tw>=20])); print('  spot    ',one(q[q.st>=20])); u=q.tw.fillna(q.st); print('  recorded, spot where missing',one(q[u>=20])); print('  dropped',one(q[~(u>=20)])); cmp(q,q[u>=20],ds,nm)
    print('  disagree',((q.tw>=20)!=(q.st>=20))[q.tw.notna()&q.st.notna()].sum(), 'mean diff',(q.tw-q.st).abs().mean())
e=z[z.day.isin(E16)]; print(e.groupby('day').agg(n=('c','size'),miss=('tw',lambda v:v.isna().sum()),same=('st','mean'),tw=('tw','mean')).round(1))
