from common import *
for ds in('30','early'):
    T=load(ds); T.to_pickle(W+f'T{ds}.pkl'); F=fam_trades(T); F.to_pickle(W+f'F{ds}.pkl')
    g=T.groupby('fam'); print(ds,len(F))
    print(pd.DataFrame(dict(books=g.book.nunique(),rows=g.size(),ev=F.groupby('fam').size(),days=F.groupby('fam').day.nunique(),avg=F.groupby('fam').cost.mean().round(2),lost=F.groupby('fam').cost.apply(lambda v:(v<=0).mean()).round(2),hold=F.groupby('fam').hold_min.median().round(1))).to_string())
T=load('30'); X=T[~T.fam.isin(['ACCOUNT','CONTROL'])]
bd=X.groupby(['day','book']).cost.apply(lambda v:((1+v/100).prod()-1)*100).unstack()
fd=X.groupby(['day','fam']).cost.mean().unstack()
for d in Q.L30:
    D=B.day(d); s=D.spot; o=lambda h,m:(h-9)*3600+m*60
    q=s[o(9,15):o(15,30)]; q=q[q>0]; op=q[0]
    r=lambda a,b:np.nanmax(s[a:b])-np.nanmin(s[a:b]); b=bd.loc[d].dropna()
    f=fd.loc[d].dropna().sort_values()
    x=X[X.day==d]
    print(d,'dte',int(x.dte.min()),f"r945 {r(o(9,15),o(9,45)):.0f} m945 {s[o(9,45)]-op:+.0f} r1030 {r(o(9,15),o(10,30)):.0f} m1030 {s[o(10,30)]-op:+.0f} day {q[-1]-op:+.0f} rng {np.nanmax(q)-np.nanmin(q):.0f} | books up {int((b>0).sum())}/{len(b)} median {b.median():+.1f} | worst {f.index[0]} {f.iloc[0]:+.1f},{f.index[1]} {f.iloc[1]:+.1f} best {f.index[-1]} {f.iloc[-1]:+.1f},{f.index[-2]} {f.iloc[-2]:+.1f}")
