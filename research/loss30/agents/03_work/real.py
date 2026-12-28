import sys,warnings; warnings.filterwarnings('ignore'); import pandas as pd,numpy as np; from rules import *
M=pd.read_pickle('M.pkl'); rows=[]
for day,g in M.groupby('day'):
    s=Day(day); D=s.D
    for ix,r in g.iterrows():
        i=int(r.t_in)-D.base-1; z=min(int(r.t_out)-D.base,B.N-1); d=1 if r.rr=='CE' else -1; k=D.ix[r.key]
        o=dict(ix=ix,i=i)
        try: o['dear60']=fair(s,i,d,r.strike,k)
        except Exception: o['dear60']=None
        try: o['pair60']=pair(s,i,r.strike)
        except Exception: pass
        x=(s.sp[i+1:z+1]-s.sp[i+1])*d; o.update(best=x.max() if len(x) else 0,pts=x[-1] if len(x) else 0,t5=next((n for n,v in enumerate(x) if v>=5),None),m5=next((n for n,v in enumerate(x) if v<=-5),None))
        for w in(5,15,30,60): o[f'n{w}']=(s.sp[min(i+1+w,B.N-1)]-s.sp[i+1])*d; b=D.bid[k,min(i+1+w,B.N-1)]; o[f'o{w}']=(b/D.ask[k,i+1]-1)*100 if D.ask[k,i+1]>0 else None
        rows.append(o)
A=M.join(pd.DataFrame(rows).set_index('ix')); A.drop(columns=[c for c in A if c[:2]=='w_' and c not in('w_ep_type','w_strad_chg5','w_pair_chg1','w_bn300','w_bn60')]).to_pickle('A.pkl')
A['nz']=np.where(A.dte==0,'EXP','NORM'); pd.set_option('display.width',260,'display.max_columns',40,'display.max_rows',200)
print('Nifty points our way buy to sale:'); print(A.groupby(['period','nz'])[['pts','n5','n15','n30','n60']].mean().round(2)); print(A.groupby(['period','nz']).pts.agg(['std','size']).round(1))
print('straight losers: median secs to 5 pts against',A[A.how=='STRAIGHT'].m5.median(),'share never 5 for',A[A.how=='STRAIGHT'].t5.isna().mean(),'pts lost',A[A.how=='STRAIGHT'].pts.mean(),'share 5 against first',((A.m5.fillna(1e9)<A.t5.fillna(1e9))&(A.how=='STRAIGHT')).sum()/(A.how=='STRAIGHT').sum())
f=A.m5.fillna(1e9)<A.t5.fillna(1e9); print('5 against before 5 for: n',f.sum(),'lost',(A.cost[f]<=0).mean(),'avg',A.cost[f].mean(),'| other',(A.cost[~f]<=0).mean(),A.cost[~f].mean(),'| winners among them',(A.cost[f]>0).sum())
for c,b in(('dear60',[-99,-2,-1,0,1,2,99]),('pair60',[-99,-.6,-.3,0,.3,.6,99])):
    for p in('last30','early16'):
        for nz in('NORM','EXP'):
            x=A[(A.period==p)&(A.nz==nz)&A[c].notna()]; g=x.groupby(pd.cut(x[c].astype(float),b)); print(c,p,nz,' | '.join(f"{k}: n{len(v)} lost {(v.cost<=0).mean():.0%} straight {(v.how=='STRAIGHT').mean():.0%} {v.cost.mean():+.2f}" for k,v in g if len(v)))
L=A[A.period=='last30']; col='day time book rr strike minute dte entry cost before_cost peak_bid hold_min slip_pct spread_pct prem60 prem300 vs_avg10 pos10 iv_rise dear_n dear60 pair60 best pts n5 n15 n30 n60 reason w_ep_type'.split()
L['time']=pd.to_datetime(L.t_in+19800,unit='s').dt.strftime('%H:%M:%S')
for n,x in(('WORST STRAIGHT',L[L.how=='STRAIGHT'].nsmallest(9,'cost')),('NORMAL DAYS STRAIGHT',L[(L.how=='STRAIGHT')&(L.dte>0)].nsmallest(8,'cost')),('WORST DEAR',L[L.dear].nsmallest(9,'cost')),('GAVE BACK',L[(L.cost<=0)&(L.peak_bid>=10)].assign(g=lambda v:v.peak_bid-v.cost).nlargest(9,'g'))): print(n); print(x[col].round(2).to_string(index=False))
