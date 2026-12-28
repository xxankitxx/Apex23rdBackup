from lib import *
import sqlite3
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries"))
T=pd.concat([pd.read_parquet(W+'data/'+f) for f in sorted(os.listdir(W+'data')) if f.startswith('ty_')]); rng=np.random.default_rng(2)
x0=T.day.map(EXP)==T.day; T=T[~(x0&(T.i>19800))]; T.loc[T.prem<30,['o5','o15','o30']]=np.nan; days=sorted(T.day.unique()); H=days[len(days)//2]
def ci(g,c):
    a=g.groupby('day')[c].agg(['sum','count']); k=rng.integers(0,len(a),(1500,len(a))); m=a['sum'].values[k].sum(1)/a['count'].values[k].sum(1); return f"{g[c].mean():+.2f} ({np.percentile(m,5):+.2f},{np.percentile(m,95):+.2f})"
print(len(days),days[0],days[-1])
for s in('mr','price'):
    S=T[(T.sig==s)&(T.rnd==0)].copy(); Z=T[(T.sig==s)&(T.rnd==1)]; th={}
    for q in(.5,.2,.05):
        v=[]; t={}
        for d,g in S.groupby('day'): t[d]=np.quantile(v,1-q) if len(v)>50 else np.nan; v+=g.st.tolist()
        th[q]=S.day.map(t)
    for nm,g in [('random',Z),('all',S)]+[(f'top {q}',S[S.st>=th[q]]) for q in(.5,.2,.05)]+[(f'premium<={p}',S[S.prem<=p]) for p in(120,80,50)]:
        print(s,nm,len(g),g.day.nunique(),'future points:',*[f"{h//60}m {ci(g,f'f{h}')}" for h in(60,300,900,1800)])
        o=[]
        for h in(5,15,30):
            y=g.dropna(subset=[f'o{h}']).sort_values(['day','i']); keep=[]; ld=None; fr=-1        # one position at a time
            for d,i in zip(y.day,y.i):
                if d!=ld: ld=d; fr=-1
                k=i>=fr; keep.append(k); fr=i+h*60+60 if k else fr
            y=y[keep]; dd=y.groupby('day')[f'o{h}'].apply(lambda v:((1+v/100).prod()-1)*100)
            o.append(f"{h}m n{len(y)} {ci(y,f'o{h}')} halves {y[y.day<H][f'o{h}'].mean():+.2f}/{y[y.day>=H][f'o{h}'].mean():+.2f} day {dd.mean():+.1f} up {(dd>0).sum()}/{len(dd)}")
        print('     option net:',' | '.join(o))
