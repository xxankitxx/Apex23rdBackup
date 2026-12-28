from lib import *
A,B=load(); G=index(B); S=starts(); print('no source',A.src.isna().sum())
A['bi']=[find(G,r.day,r.src,r.key,r.t_in-5,-1,12) for r in A.itertuples()]
m=A.bi.notna(); A['bcost']=[B.cost.get(i) if i==i and i is not None else np.nan for i in A.bi]; A['bout']=[B.t_out.get(i) if i==i and i is not None else np.nan for i in A.bi]; A['bin']=[B.t_in.get(i) if i==i and i is not None else np.nan for i in A.bi]
print('unmatched',(~m).sum()); print(A[~m].groupby(['book','src'],dropna=False).size().to_string())
A.to_pickle('A.pkl')
rows=[]
for a,g in A.groupby('book'):
    g=g[g.day>='2026-11-12']; ds=[d for d in L.L30 if d>=S[a]]; dv=money(g,ds); l=g[g.cost<=0]; td=set(g.day)
    x=dict(account=a,days=len(ds),trades=len(g),lost=len(l),straight=(l.how=='STRAIGHT').sum(),small_up=(l.how=='SMALL_UP').sum(),up5=(l.how=='UP_5').sum(),up10=(l.how=='UP_10').sum(),costs_only=int(l.costs_only.sum()),dear=int(g.dear.sum()),dear_lost=int((g.dear&(g.cost<=0)).sum()),dear_avg=g[g.dear].cost.mean(),fair_avg=g[~g.dear].cost.mean(),avg=g.cost.mean(),before=g.before_cost.mean(),losing_days=sum(dv[d]<=0 for d in td),none=len(ds)-len(td),rs_fresh=dv.sum()*1000,mid=dv.median(),grow=np.prod(1+dv/100))
    rows.append(x)
R=pd.DataFrame(rows).round(2); R.to_csv('accounts.csv',index=False); pd.set_option('display.width',300); print(R.to_string(index=False))
print('\nLOSSES BY SOURCE BOOK (lost/trades, sum%)')
for a,g in A[A.day>='2026-11-12'].groupby('book'):
    z=g.groupby('src').cost.agg([lambda v:(v<=0).sum(),'size','sum',lambda v:v[v<=0].sum()]); z.columns=['l','n','s','ls']; z=z.sort_values('ls'); print(a,'; '.join(f"{i} {int(r.l)}/{int(r.n)} net {r.s:+.0f} losses {r.ls:.0f}" for i,r in z.iterrows()))
