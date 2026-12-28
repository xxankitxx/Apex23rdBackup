from a import *
X,F=load(); print(X.groupby(['kind','period']).size()); print(X.day.nunique()); C=cuts(X,.8); print(X[X.kind=='book'].groupby('exp')[M+['fairgap','fg_in','fg_out']].describe(percentiles=[.05,.5,.8,.9,.95]).T.unstack().round(2).iloc[:, :].to_string()[:6000])
print(X[X.kind=='book'][M].corr('spearman').round(2).to_string()); print(X[M].isna().groupby(X.kind).mean().round(2).to_string())
Lo=cuts(X,.2)
for kind in ('book','random'):
  for per in ('last30','early16'):
    for e in (True,False):
        x=X[(X.kind==kind)&(X.period==per)&(X.exp==e)]; print('\n',kind,per,'EXPIRY' if e else 'other','n',len(x),'days',x.day.nunique(),'avg %.2f lost %.0f%%'%(x.cost.mean(),100*(x.cost<=0).mean()))
        for m in M:
            y=x[x[m].notna()]
            if len(y)<200: continue
            hi,lo=y[m]>=C[m,e],y[m]<=Lo[m,e]; r=diff(y,hi); s=diff(y,lo)
            if r and s: print(f"  {m:7s} dearest5th {r[0]:+.2f} lost {100*(y[hi].cost<=0).mean():.0f}% (n{hi.sum()}) range {r[2].round(2)} minus rest {r[3].round(2)} | middle {y[~hi&~lo].cost.mean():+.2f} | cheapest {s[0]:+.2f} lost {100*(y[lo].cost<=0).mean():.0f}% minus rest {s[3].round(2)}")
