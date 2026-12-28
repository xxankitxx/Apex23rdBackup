import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,bench as B,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
BK='straddle_spike futures_only random_entry premium_momentum fade_switch fade_switch_r002 fade20 fade60 fade60x fade3x'.split()
T=Q.t30();E=Q.early()
print('days',Q.L30[0],Q.L30[-1],Q.E16[0],Q.E16[-1])
for n,X in(('30',T),('E',E)):
    X=X[X.book.isin(BK)].copy()
    X['gross']=(X.ret); X['mm']=X.cost+B.FEES
    X['nif']=np.nan
    for d,g in X.groupby('day'):
        D=B.day(d)
        for r in g.itertuples():
            i,j=D.sec(r.t_in),D.sec(r.t_out); s=1 if r.rr=='CE' else -1
            if 0<=i<B.N and j<B.N: X.loc[r.Index,'nif']=s*(D.spot[j]-D.spot[i])
    if n=='30': X.to_pickle('own30.pkl')
    else: X.to_pickle('ownE.pkl')
    for b in BK:
        x=X[X.book==b]
        if not len(x): continue
        c=Q.card(x); dl=Q.daily(x)
        print(n,b,c,'| rec gross %.2f netlast %.2f nif %.2f winNif %.0f%% hold med %.1f spread %.2f'%(x.gross.mean(),x.cost.mean(),x.nif.mean(),100*(x.nif>0).mean(),x.hold_min.median(),x.spread_pct.mean()))
        print('    dte0 n %d avg %.2f gross %.2f | other n %d avg %.2f gross %.2f'%((x.dte==0).sum(),x[x.dte==0].cost.mean(),x[x.dte==0].gross.mean(),(x.dte>0).sum(),x[x.dte>0].cost.mean(),x[x.dte>0].gross.mean()), 'worst days',dl.nsmallest(3).round(1).to_dict(),'best',dl.nlargest(2).round(1).to_dict())
        r=x.reason.str.extract(r'^([A-Z0-9\-_]+)')[0]; print('   ',x.groupby(r).cost.agg(['size','mean']).round(2).T.to_dict())
