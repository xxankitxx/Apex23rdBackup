"""The six books against docs/192 and docs/193 for the same 30 sessions (12 Nov to 24 Dec) and the 16 before."""
import hdr, numpy as np, pandas as pd
D=pd.read_pickle('D.pkl.gz'); days=sorted(D.day.unique()); L30=days[-30:]; D['last30']=D.day.isin(L30); print('last 30:',L30[0],'to',L30[-1],'| before:',days[0],'to',days[-31],len(days)-30)
SIX={'apex_edge':'Pullback','spot_orb45':'Opening range','conductor':'Live account','noise_brk':'Breakout','ts_c20_9y':'Leader','random_entry':'Compare random'}
D['l195']=D.res<0; D['l192']=D.real<=0
reason={'gap':D.gap=='True','price':(D.st=='seen')&~(D['align'].abs()<=1),'few':(D.st=='seen')&~(D.share>=.8),'hole':(D.st=='seen')&~(D.gapmax<=10),'late':(D.st=='seen')&~(D.first_s<=5),'unseen':D.st!='seen'}
rows=[]
for b,n in SIX.items():
    for per,m in(('30 sessions',D.last30),('16 before',~D.last30),('all 46',D.day!='')):
        x=D[(D.book==b)&m]; 
        if not len(x): continue
        o=x.ok; y=x[o]
        rows.append(dict(book=n,period=per,rows=len(x),lost195=int(x.l195.sum()),lost192=int(x.l192.sum()),avg195=round((x.res/(x.paid_per_unit*x.qty)*100).mean(),2),avg192=round(x.real.mean(),2),straight193=int((x.l192&(x.peak192<1)).sum()),gave193=int((x.l192&(x.peak192>=5)).sum()),
          screened=int(o.sum()),sW=int((y.res>0).sum()),sL=int(y.l195.sum()),sNoGreen=int((y.l195&(y.best_net<=0)).sum()),sGe5=int((y.l195&(y.hi>=5)).sum()),allNoGreen=int((x.l195&(x.best_net<=0)).sum()),allGe5=int((x.l195&(x.hi>=5)).sum()),
          outW=int((x[~o].res>0).sum()),outL=int(x[~o].l195.sum()),avg_in=round((y.res/(y.paid_per_unit*y.qty)*100).mean(),2),avg_out=round((x[~o].res/(x[~o].paid_per_unit*x[~o].qty)*100).mean(),2),**{'why_'+k:int((v&(D.book==b)&m).sum()) for k,v in reason.items()}))
R=pd.DataFrame(rows); pd.set_option('display.width',260,'display.max_columns',40); print(R.iloc[:,:10].to_string(index=False)); print(R.iloc[:,[0,1]+list(range(10,20))].to_string(index=False)); print(R.iloc[:,[0,1]+list(range(20,R.shape[1]))].to_string(index=False))
print('\ntrades the two ways of counting judge differently (30 sessions):')
for b,n in SIX.items():
    x=D[(D.book==b)&D.last30&(D.l192!=D.l195)]; print(' ',n,len(x),'| lost only in 192',int((x.l192&~x.l195).sum()),'| lost only in 195',int((x.l195&~x.l192).sum()),'|',[(r.day[5:],r.time_in,round(r.res/(r.paid_per_unit*r.qty)*100,2),round(r.real,2)) for r in x.head(6).itertuples()])
q=D[D.st=='seen']; print('\nall books, rows seen: lost share screened %.1f %% (%d rows), left out %.1f %% (%d rows)'%(100*(q[q.ok].res<0).mean(),int(q.ok.sum()),100*(q[~q.ok].res<0).mean(),int((~q.ok).sum())))
A=q[q.ok]; al=(A.res/(A.paid_per_unit*A.qty)*100); B=q[~q.ok]; bl=(B.res/(B.paid_per_unit*B.qty)*100); print('average result: screened %.2f %%, left out %.2f %%'%(al.mean(),bl.mean()))
W=D[D.res>0]; print('winners of +20 % or more: rows',int((W.res/(W.paid_per_unit*W.qty)*100>=20).sum()),'left out by the screen',int(((W.res/(W.paid_per_unit*W.qty)*100>=20)&~W.ok).sum()))
