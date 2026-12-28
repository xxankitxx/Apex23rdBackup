import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,bench as B,numpy as np,pandas as pd
pd.set_option('display.width',220)
BK='s01_transmit s01_ctl_cash s01_ctl_sfut s03_recruit p02_clock p02_top1 p02_ctl_mom p05_adaptive random_entry'.split()
T=Q.t30(); T=T[T.book.isin(BK)].copy()
T['spr']=T.cost-((T.exit/T.entry-1)*100)      # cost paid vs book price
def gross(r):
    D=B.day(r.day);k=D.ix[B.key(r)];i,j=D.sec(r.t_in),D.sec(r.t_out)
    a=(D.bid[k,i]+D.ask[k,i])/2;b=(D.bid[k,j]+D.ask[k,j])/2
    return (b/a-1)*100
T=T.sort_values('day'); T['mid']=[gross(r) for r in T.itertuples()]
T.to_pickle('T.pkl')
rng=np.random.default_rng(1)
for b in BK:
    x=T[T.book==b]; g=x.groupby('day'); s=g.mid.sum().values;n=g.size().values
    m=[(lambda i:s[i].sum()/n[i].sum())(rng.integers(0,len(s),len(s))) for _ in range(2000)]
    print(b,Q.card(x)); print('   before costs avg %.2f (%.2f to %.2f) med %.2f | days up before %d after %d of %d | cost %.2f | hold med s %.0f'%(x.mid.mean(),*np.percentile(m,[5,95]),x.mid.median(),(g.mid.sum()>0).sum(),(g.cost.sum()>0).sum(),len(n),(x.mid-x.cost).mean(),x.hold_min.median()*60))
    e=x.assign(e=x.dte==0).groupby('e').agg(n=('cost','size'),mid=('mid','mean'),cost=('cost','mean')).round(2); print('   exp/non',e.to_dict('index'))
    q=x.assign(r=x.reason.str.split('(').str[0].str.strip().str[:22]).groupby('r').agg(n=('cost','size'),mid=('mid','mean'),cost=('cost','mean'),h=('hold_min',lambda v:v.median()*60)).round(2).sort_values('n',ascending=False).head(7); print(q.to_string())
    d=Q.daily(x); print('   best day %.1f worst %.1f'%(d.max(),d.min()), 'CE/PE',x.groupby('rr').cost.agg(['size','mean']).round(2).to_dict('index'),'was up>=5 lost',((x.peak_bid>=5)&(x.cost<=0)).sum(),'never up 1%',((x.peak_bid<1)&(x.cost<=0)).sum())
