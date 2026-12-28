import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
pd.set_option('display.width',300,'display.max_columns',60,'display.max_rows',400)
F=L.facts(); FAM='c20_8x c20_9x c20_9t c20_9v c20_9e c20_9h c20_9s c20_9y c20_9x_r002 c20_9x_r004 RAW'.split()
A=F[(F.period=='last30')&F.book.isin(FAM)].copy(); A['exp']=A.expiry==A.day
r=[]
for b in FAM:
    for e in (True,False,None):
        g=A[(A.book==b)&((A.exp==e) if e is not None else True)]
        if not len(g): continue
        d=((1+g.cost/100).groupby(g.day).prod()-1)*100
        r.append(dict(book=b,day={True:'expiry',False:'other',None:'all'}[e],trades=len(g),days=len(d),losing_days=int((d<=0).sum()),lost=int((g.cost<=0).sum()),straight=int((g.how=='STRAIGHT').sum()),small=int((g.how=='SMALL_UP').sum()),up5=int((g.how=='UP_5').sum()),up10=int((g.how=='UP_10').sum()),costs_only=int(g.costs_only.sum()),avg=round(g.cost.mean(),2),dear=int(g.dear.sum()),dear_lost=int((g.dear&(g.cost<=0)).sum()),dear_avg=round(g[g.dear].cost.mean(),2),fair_avg=round(g[~g.dear].cost.mean(),2)))
print(pd.DataFrame(r).to_string())
A['buy']=A.groupby(['day','rr','strike',A.t_in.round()]).ngroup(); A['hm']=pd.to_datetime(A.t_in+19800,unit='s').dt.strftime('%H:%M:%S'); A['hx']=pd.to_datetime(A.t_out+19800,unit='s').dt.strftime('%H:%M:%S')
c=['day','hm','hx','rr','strike','entry','exit','cost','how','reason','prem60','prem120','slip_pct','fill_delay','iv_rise','iv_in','dip120','t_peak','peak_bid','low_bid','after10','nifty60','dear_n']
y=A[A.book=='c20_9y']
for e in (True,False):
    g=y[y.exp==e]; print('\nEXP' if e else '\nNORM','worst straight'); print(g[g.how=='STRAIGHT'].nsmallest(9,'cost')[c].to_string())
    print('dear lost'); print(g[g.cost<=0].nlargest(8,'prem120')[c].to_string()); print('dear by slip'); print(g.nlargest(8,'slip_pct')[c].to_string()); print('give back'); print(g[(g.cost<=0)].nlargest(8,'peak_bid')[c].to_string())
print(y.groupby(['exp','reason']).cost.agg(['size','sum','mean']).round(1))
g=y[y.exp]; print(g.groupby('day').agg(n=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),straight=('how',lambda v:(v=='STRAIGHT').sum()),sum=('cost','sum'),best=('cost','max'),prem120=('prem120','mean')).round(1))
