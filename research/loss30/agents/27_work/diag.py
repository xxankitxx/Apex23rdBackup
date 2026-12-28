import pickle,pandas as pd,numpy as np
W='D:/ApexOptions/research/loss30/agents/27_work/'; r=[]
for p in (0,1,2): r+=pickle.load(open(W+f'diag{p}.pkl','rb'))[0]
D=pd.DataFrame(r,columns='day book exp cost direction decay gap ask hold nifty'.split())
for c in ('direction','decay','gap'): D[c]=100*D[c]/D.ask
D['charges']=-.3; pd.set_option('display.width',250); days=sorted(D.day.unique()); D['p']=np.where(D.day.isin(days[-30:]),'last30','early')
g=D.groupby('book').agg(n=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),cost=('cost','mean'),direction=('direction','mean'),decay=('decay','mean'),gap=('gap','mean'),hold_min=('hold',lambda v:v.mean()/60),nifty=('nifty','mean')); print(g.round(2).to_string())
print(D.groupby(['p','book'])[['cost','direction','decay','gap','nifty']].mean().round(2).to_string()); print(D.groupby(['exp','book'])[['cost','direction','decay','gap','nifty']].mean().round(2).to_string())
L=D[D.cost<=0]; print('losers'); print(L.groupby('book').agg(n=('cost','size'),cost=('cost','mean'),direction=('direction','mean'),decay=('decay','mean'),gap=('gap','mean'),wrong=('nifty',lambda v:(v<=0).mean()),would_win=('direction',lambda v:(v>.3).mean())).round(2).to_string())
D['only_decay_cost']=(D.cost<=0)&(D.direction>0); print(D.groupby('book').only_decay_cost.agg(['sum','mean']).round(2).to_string())
