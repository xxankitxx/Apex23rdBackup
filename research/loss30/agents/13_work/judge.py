import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
X=pd.read_pickle('X.pkl'); R=pd.read_pickle('R.pkl'); BK=list(dict.fromkeys(X.book)); rng=np.random.default_rng(5)
DL=sorted(X[X.period=='last30'].day.unique()); odd=set(DL[::2])
def dayp(c,d,ds): return pd.Series(c).groupby(np.asarray(d)).apply(lambda v:((1+v/100).prod()-1)*100).reindex(ds).fillna(0)
S={}
for n in (.1,.3,.6): S[('1 CAP',n)]=('f',X.cap<=n)
for n in (10,20,40): S[('2 LIMIT',n)]=('r',f'lim{n}',None)
for n in (4,6,8): S[('3 BURST',n)]=('f',X.burst>=n)
for n in (.5,.6,.7): S[('4 LEAN',n)]=('f',X['lean']>=n)
for n in (0,.3,.6): S[('5 TICKING',n)]=('f',X.tick>=n)
for n in (8,10,15): S[('6 WIDE',n)]=('r',f'wide{n}',f'widet{n}')
for n in (3,5,8): S[('7 INDEX',n)]=('r',f'say{n}',f'sayt{n}')
for n in (20,40,60): S[('8 NEVER UP',n)]=('r',f'nev{n}',f'nevt{n}')
rows=[]; res=[]
for b in BK:
  G=X[X.book==b].sort_values(['day','t_in'])
  for (idea,n),q in S.items():
    if q[0]=='f': m=q[1][G.index]; new=G.cost.where(m); 
    else:
        new=G[q[1]].copy()
        if q[2]:
            free=-1; day=None; keep=[]
            for d,i,t in zip(G.day,G.i,G[q[2]]):
                if d!=day: day,free=d,-1
                if i<free: keep.append(False); continue
                keep.append(True); free=t+(0 if t is None else 60*(q[1][:3] in('wid','say') and False))
            new=new.where(np.array(keep))
    ch=(new.isna()|((new-G.cost).abs()>1e-3)); r=dict(idea=idea,set=n,book=b)
    for per in ('last30','early16'):
        g=G[G.period==per]; nn=new[g.index]; ds=sorted(g.day.unique()) if per=='early16' else DL
        a=dayp(g.cost,g.day,ds); z=dayp(nn.dropna(),g.day[nn.notna()],ds)
        for d in ds: rows.append((idea,n,b,d,round(a[d],2),round(z[d],2),int(ch[g.index][g.day==d].sum())))
        if per=='early16': r['early']=round((z-a).mean(),1); r['early_avg']=round(nn.mean(),2); continue
        y=(z-a); r.update(old=round(g.cost.mean(),2),n=int(nn.notna().sum()),of=len(g),avg=round(nn.mean(),2),lost=int((nn<=0).sum()),lostday=int((z<=0).sum()),oldlost=int((a<=0).sum()),
            changed=int(ch[g.index].sum()),odd=round(nn[g.day.isin(odd)].mean(),2),even=round(nn[~g.day.isin(odd)].mean(),2),daynew=round(z.mean(),1),dgain=round(y.mean(),1))
        if q[0]=='f' or idea=='2 LIMIT':
            out=nn.isna(); r['winlost']=int((g.cost[out]>0).sum()); r['lossaved']=int((g.cost[out]<=0).sum())
            c=g.cost.values; k=int(nn.notna().sum()); 
            if k: r['beats']=round(100*np.mean([c[rng.choice(len(c),k,False)].mean()<nn.mean() for _ in range(1000)]))
        else:
            r['winlost']=int(((g.cost>0)&(nn<=0)).sum()); r['lossaved']=int(((g.cost<=0)&(nn>0)).sum())
        w=nn.dropna(); wd=w.groupby(g.day[w.index]).sum(); 
        if len(wd)>1: r['nobest']=round((w.sum()-wd.max())/(len(w)-(g.day[w.index]==wd.idxmax()).sum()),2)
        r['same']=round(g.cost[nn.notna()].mean(),2)
    res.append(r)
T=pd.DataFrame(res); T.to_csv('summary.csv',index=False); pd.DataFrame(rows,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv('rules.csv',index=False)
pd.set_option('display.width',260); pd.set_option('display.max_columns',50); pd.set_option('display.max_rows',500)
print(T.sort_values(['idea','book','set']).to_string(index=False))
q=R.assign(t=np.where(R.book.str.startswith('p0'),'p',np.where(R.book=='s03_recruit','s03','s01'))); print(q.groupby('t').mean(numeric_only=True).round(2).T); print('all',q.mean(numeric_only=True).round(2).to_dict())
for n in(4,6,8): print('random burst',n,q[q.burst>=n].groupby('t').own.agg(['size','mean']).round(2).to_dict('index'))
