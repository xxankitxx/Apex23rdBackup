from c1 import *
import glob
_,fam,GF=pd.read_pickle(W+'panel.pkl'); B=sorted({k[0] for k in GF}); days=L.ALL; T=np.array([[len(GF.get((b,d),())) for d in days] for b in B]); A=np.zeros((4,len(B),46))
for i,b in enumerate(B):
    for j,d in enumerate(days):
        o=dayres((b,),{(b,d):[x[:3] for x in GF.get((b,d),())]},d); c=[x[0] for x in o]; A[:,i,j]=comp(o),len(c),sum(x<=0 for x in c),sum(c)
P=[(b,) for b in B]; I=np.array([[i,i] for i in range(len(B))]); st=np.array([np.flatnonzero(t)[0] if t.any() else 9999 for t in T]); rn=rnd(A,T,I,st,16,1,1); log=[]
for w in range(5):
    ch=walk(A,T,I,st,16,1,1,w); X=take(A,ch,16); s=full(X,rn); print(NM[w],{k:s[k] for k in ('losing_days','trades','lost','avg_trade','avg_day','no_best3','growing','random_day','luck_day')},pd.Series([B[i] for i in ch]).value_counts().head(4).to_dict(),'now',B[ch[-1]])
    for j,d in enumerate(L.L30): log.append((NM[w]+' (all 113 books, copies kept)','size 1 step 1',B[ch[j]],d,'',round(X[0][j],3),int(X[1][j])))
pd.DataFrame(log,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(W+'r_all113.csv',index=False)
R=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(W+'r_*.csv'))]); R['old_day_pct']=pd.to_numeric(R.old_day_pct,errors='coerce').round(2); R['new_day_pct']=R.new_day_pct.round(2); R.to_csv(W+'rules.csv',index=False); print(len(R),R.groupby(['idea','setting']).ngroups)
y=pd.read_csv(W+'r_walk2y.csv'); y['pull']=y.book.str.contains('apex_edge'); print(y.groupby(['idea','setting']).pull.sum()); 
v=pd.read_csv(W+'r_walk30.csv'); v=v[~v.idea.str.contains('no Pull')]; v['h']=v.day.map({d:i<15 for i,d in enumerate(L.L30)}); print(v.groupby(['idea','setting','h']).new_day_pct.mean().unstack().round(1)); p=v[v.setting=='size 2 step 5'].drop_duplicates('day'); print('pair halves',p.groupby('h').old_day_pct.mean())
z=v.assign(b=v.new_day_pct-v.old_day_pct).groupby(['idea','setting']).b.agg([lambda q:(q>.01).sum(),lambda q:(q<-.01).sum(),'mean']); print(z.round(2)); 
r=np.random.default_rng(1); 
for k,q in v.assign(b=v.new_day_pct-v.old_day_pct).groupby(['idea','setting']).b: print(k,np.percentile([q.values[r.integers(0,30,30)].mean() for _ in range(2000)],[5,95]).round(1))
