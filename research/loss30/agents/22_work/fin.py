from lib import *
P=np.array([dd(tuple(PAIR),d)[0] for d in DAYS]); R=mat(FAM); A=np.array([awake(FAM,i) for i in range(ND)]); o=[]
best=(0,)
for j,b in enumerate(FAM):
    z=(R[:,j]-P); 
    for i in range(10,ND+1):
        m=A[:i,j]; n=m.sum()
        if n<10: continue
        t=z[:i][m].mean()/(z[:i][m].std(ddof=1)/n**.5)
        if t>=1: best=max(best,(round(t,2),b,DAYS[i-1]))
    m=A[:,j]; o.append((round(z[m].mean()/(z[m].std(ddof=1)/m.sum()**.5),2),b,int(m.sum()),round(z[m].mean(),2)))
print('against the pair, today: t, book, days, gain a day',sorted(o,reverse=True)[:5],'highest t ever reached on any evening',best)
s=open('day.py').read(); exec('def stay'+s.split("def stay")[1].split("odd=")[0])
T,D=pickle.load(open('two.pkl','rb')); X=pd.DataFrame(D).sort_index(); X=X[X.index<'2026-10-17'].fillna(0); V=X.values; n=len(V); AA=np.ones(V.shape,bool)
H=[stay(V,AA,2.33,j) for j in range(V.shape[1])]; z=np.mean([V[np.arange(n),h]-V[:,j] for j,h in enumerate(H)],0); print('two years t2.33 gain on staying',z.mean().round(2),boot(z),'moving',np.mean([V[np.arange(n),h].mean() for h in H]).round(2),pd.Series([X.columns[h[-1]] for h in H]).value_counts().to_dict())
