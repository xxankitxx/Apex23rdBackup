# every book: did its buys fall straight more or less often than random buys of the same day, side and hour?
import sys,warnings,numpy as np,pandas as pd; warnings.filterwarnings('ignore'); sys.path.insert(0,'D:/ApexOptions/research/loss30/agents/11_work'); from y1 import *
F=L.facts(); E=F.copy(); E['s']=np.nan; E['sec']=E.t_in.astype(int); U=E.drop_duplicates(['day','rr','strike','expiry','sec'])[['day','rr','strike','expiry','sec']].copy(); Y=pd.read_pickle(O+'y.pkl')
LIM=dict(prem60=4.72,vs_avg10=8.14,slip_pct=.3,spread_pct=.26); Y['dear']=sum((Y[k]>=v).astype(int) for k,v in LIM.items())>=2
E['dear4']=sum((E[k]>=v).astype(int) for k,v in LIM.items())>=2; out=[]
Z=pd.read_pickle(O+'z.pkl').drop(columns=['r_direct','r_t10','r_dear'])          # control: random buys of BOTH sides, same day, within 60 minutes (same-side buys before a breakout already hold its run-up)
for d,g in Z.drop_duplicates(['day','sec']).groupby('day'):
    base=B.day(d).base if hasattr(B.day(d),'base') else 0; x=Y[Y.day==d].groupby('s').agg(a=('direct','mean'),b=('t10','mean'),c=('dear','mean')); v=x.values; ss=x.index.values
    for q in g.sec:
        m=np.abs(ss-(q-base))<=3600
        if m.sum()>=10: out.append((d,q,*v[m].mean(0)))
Z=Z.merge(pd.DataFrame(out,columns='day sec r_direct r_t10 r_dear'.split()),on=['day','sec'])
def row(x,n):
    q=(x.direct-x.r_direct).groupby(x.day).agg(['sum','size']); w=(x.t10-x.r_t10).groupby(x.day).agg(['sum','size']); r=np.random.default_rng(3); ix=r.integers(0,len(q),(3000,len(q)))
    a=q['sum'].values[ix].sum(1)/q['size'].values[ix].sum(1)*100; b=w['sum'].values[ix].sum(1)/w['size'].values[ix].sum(1)
    return dict(book=n,trades=len(x),days=len(q),direct_pct=round(100*x.direct.mean(),1),random_pct=round(100*x.r_direct.mean(),1),diff=round(100*(x.direct-x.r_direct).mean(),1),lo=round(np.percentile(a,5),1),hi=round(np.percentile(a,95),1),p=round(min((a<=0).mean(),(a>=0).mean()),4),
      after10min=round(x.t10.mean(),2),random10=round(x.r_t10.mean(),2),lo10=round(np.percentile(b,5),2),hi10=round(np.percentile(b,95),2),dear_pct=round(100*x.dear4.mean()),random_dear=round(100*x.r_dear.mean()))
T=[]
for p,ds in(('last30',L.L30),('early16',L.E16)):
    z=Z[Z.day.isin(ds)]; T+=[dict(period=p,**row(x,b)) for b,x in z.groupby('book') if len(x)>=20]+[dict(period=p,**row(z.drop_duplicates(['day','rr','strike','sec']),'ALL DISTINCT'))]
    a=z.drop_duplicates(['day','rr','strike','sec']); T+=[dict(period=p,**row(a[a.dear4==v],n)) for v,n in((True,'ALL, DEAR'),(False,'ALL, NOT DEAR'))]+[dict(period=p,**row(a[(a.dte==0)==v],n)) for v,n in((True,'ALL, EXPIRY DAY'),(False,'ALL, NORMAL DAY'))]
T=pd.DataFrame(T); T.to_csv(O+'yardstick_every_book.csv',index=False); pd.set_option('display.width',250,'display.max_rows',300,'display.max_columns',30)
M=T[(T.period=='last30')&~T.book.str.startswith('conductor')&~T.book.str.startswith('trial')].sort_values('diff'); print(M.drop(columns='period').head(28).to_string(index=False)); print(M.drop(columns='period').tail(15).to_string(index=False,header=False))
print(T[T.book.isin(['ALL DISTINCT','ALL, DEAR','ALL, NOT DEAR','ALL, EXPIRY DAY','ALL, NORMAL DAY','apex_edge','spot_orb45','c20_9y']+'straddle_spike futures_only random_entry premium_momentum fade_switch fade_switch_r002'.split())].to_string(index=False))
W=T[T.period=='early16'].set_index('book'); m=M.set_index('book').join(W[['diff','trades','lo','hi']],rsuffix='_e',how='inner'); print('books in both periods',len(m),'corr of diff',m['diff'].corr(m.diff_e).round(2)); print(m[(m['hi']<0)][['trades','diff','lo','hi','p','trades_e','diff_e','lo_e','hi_e']].to_string())
