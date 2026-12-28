from lib import *; import pickle
won=(cost>0)*1.; ns=(M.how!='STRAIGHT').values*1.; same=M.same.values; bk=M.book.values
def inside(s,y):
    out=[]                        # AUC inside book and day, averaged over books by pairs, one number a day
    for d in np.unique(di[np.isfinite(s)]):
        a=b=0
        for k in np.unique(bk[di==d]):
            i=np.flatnonzero((di==d)&(bk==k)&~re&np.isfinite(y)&np.isfinite(s)); p=y[i].sum(); n=len(i)-p
            if p*n==0: continue
            u=wauc(s[i],y[i],np.ones(len(i))); w=p*n/(p+n); a+=u*w; b+=w
        if b: out.append(a/b)
    return rng(out)
# a stand-in that knows only the book: its past rates
def past(y):
    a=np.full(len(M),np.nan)
    for k in np.unique(bk):
        q=bk==k
        for d in range(S_WIDE,len(DAYS)):
            i=q&(di==d); p=q&(di<d)
            if i.any(): a[i]=(y[p].sum()+20*y[(di<d)].mean())/(p.sum()+20)
    return a
yy={'won':won,'not straight':ns,'same exit won':np.where(np.isfinite(same),same>0,np.nan).astype(float)}
fl=lambda r:tuple(float(x) for x in r)
for n,y in (('past win rate of the book',won),('past not-straight rate of the book',ns)):
    z=past(y); print(n,{k:fl(rng(list(aucs(z,v).values()))) for k,v in yy.items()},'top tenth',fl(rng(np.subtract(*money(z).T))))
for f in ('WIN_WIDE_LR','STRAIGHT_WIDE_LR','SIZE_WIDE_LR','SAME_WIDE_LR'):
    s,q=pickle.load(open(f's_{f}.pkl','rb')); print(f,'inside book and day',{k:fl(inside(s,v)) for k,v in yy.items()})
    r=pd.Series(s).groupby(di).rank(pct=True).values; top=(r>.9)&~re; mid=np.isfinite(r)&~re
    G=pd.DataFrame(dict(top=top,cost=cost,same=same,entry=M.entry if 'entry' in M else X['t.entry'],absd=X['t.absdelta'],prem60=X['t.prem60'],nif=X['t.nifty60_with'],minute=X['t.minute'],hold=(tout-t)/60,peak=M.peak_bid,won=won,w=W,g=X['w.gearing']))[mid]
    print(G.groupby('top').apply(lambda x:pd.Series({c:np.average(x[c].fillna(x[c].median()),weights=x.w) for c in G if c not in('top','w')})).round(2).to_string())
    b=pd.Series(bk[mid]); print('  books most over-chosen',(b[top[mid]].value_counts(normalize=True)-b.value_counts(normalize=True)).sort_values().dropna().round(3).tail(8).to_dict(),'under',(b[top[mid]].value_counts(normalize=True)-b.value_counts(normalize=True)).sort_values().dropna().round(3).head(6).to_dict())
    e=re&np.isfinite(s); m=np.median(s[~re&np.isfinite(s)]); print('  random_entry: upper half',round(cost[e&(s>=m)].mean(),2),(e&(s>=m)).sum(),'lower half',round(cost[e&(s<m)].mean(),2),(e&(s<m)).sum(),'same exit',round(np.nanmean(same[e&(s>=m)]),2),round(np.nanmean(same[e&(s<m)]),2))
