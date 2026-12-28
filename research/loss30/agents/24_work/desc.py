from lib24 import *
T=tag(live()); T=T[~T.book.map(isacct)]; T=T[T.book!='spot_orb45']
for f in FACTS: T['k_'+f]=T.day.map(X[f+'k'])
T['k_U']=(T.eff>=.5).astype(float); T['k_Uwide']=(T.rs>=1).astype(float); T['per']=np.where(T.day.isin(L.L30),'last30','early16')
R=[]
for (p,b),g in T.groupby(['per','book']):
    for f in FACTS+['U','Uwide']:
        for k,h in g.groupby('k_'+f):
            d=h.groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100); R.append((p,b,f,int(k),len(h),int((h.cost<=0).sum()),len(d),int((d<=0).sum()),round(h.cost.mean(),2),round(d.mean(),2)))
R=pd.DataFrame(R,columns='period book fact kind trades lost days losing_days avg_trade avg_day'.split()); R.to_csv('kinds.csv',index=False)
Gs=groups(T[T.per=='last30']); pickle.dump(Gs,open('groups.pkl','wb')); print(len(Gs),'different books'); print([g for g in Gs if len(g)>1])
print('days per kind',{f:X.loc[L.L30][f+'k'].value_counts().to_dict() for f in FACTS}); print('early',{f:X.loc[L.E16][f+'k'].value_counts().to_dict() for f in FACTS})
rep=[g[0] for g in Gs]
for f in ('E','T','Y','G','R45','V','W45','U'):
    r=R[(R.period=='last30')&(R.fact==f)&R.book.isin(rep)]; print('\n',f)
    p=r.assign(x=r.lost.astype(str)+'/'+r.trades.astype(str)+' '+r.losing_days.astype(str)+'/'+r.days.astype(str)+' '+r.avg_trade.map('{:+.2f}'.format)+' d'+r.avg_day.map('{:+.1f}'.format)).pivot(index='book',columns='kind',values='x'); print(p.reindex(rep).to_string())
