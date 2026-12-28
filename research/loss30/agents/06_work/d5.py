import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np,pandas as pd,bench as B
X=pd.read_pickle('D:/ApexOptions/research/loss30/agents/06_work/X.pkl'); X=X[X.period=='last30'].sort_values('t_in')
# one event = same day, contract, bought within 60 s
X['ev']=((X.day!=X.day.shift())|0).cumsum(); ev=[];last={};n=0
for r in X.itertuples():
    k=(r.day,r.rr,r.strike)
    if k in last and r.t_in-last[k][0]<=60: ev.append(last[k][1])
    else: n+=1; ev.append(n)
    last[k]=(r.t_in,ev[-1])
X['ev']=ev; E=X.groupby('ev').agg(books=('book',lambda v:' '.join(sorted({q[4:] for q in v}))),nb=('book','nunique')); 
def show(q,t,by,asc,n=6):
    q=q.sort_values(by,ascending=asc).drop_duplicates('ev').head(n); print('\n###',t)
    for r in q.itertuples():
        D=B.day(r.day); sp=pd.Series(D.spot).ffill().values; k=D.ix[B.key(r)]; i=D.sec(r.t_in); z=D.sec(r.t_out); d=1 if r.rr=='CE' else -1; tm=lambda j:pd.Timestamp((D.base+int(j)),unit='s',tz='Asia/Kolkata').strftime('%H:%M:%S')
        print(f"{r.day} {tm(i)}-{tm(z)} {r.strike:.0f}{r.rr} {r.kind} {r.book} (+: {E.books[r.ev]}) cost {r.cost:+.1f} how {r.how} ask {D.ask[k,i]:.2f} soldbid {D.bid[k,min(z+1,24598)]:.2f} peak {r.peak_bid:+.1f}@{r.t_peak:.1f}m low {r.low_bid:+.1f} after10 {r.after10} | prem60 {r.prem60:+.1f} 300 {r.prem300:+.1f} avg10 {r.vs_avg10:+.1f} pos10 {r.pos10:.2f} slip {r.slip_pct:+.2f} spr {r.spread_pct:.2f} brk {getattr(r,'brk')} run {r.run} opp {r.opp} lvl {r.lvl} | nifty -5m {sp[max(0,i-300)]:.0f} -1m {sp[i-60]:.0f} buy {sp[i]:.0f} best {(sp[i:z+1]*d).max()*d:.0f} out {sp[z]:.0f} | fwd1/3/5/10m opt% {[round(float(100*(D.bid[k,min(i+u,24599)]/D.ask[k,i]-1)),1) for u in (60,180,300,600)]} | {r.reason[:60]}")
show(X[X.how=='STRAIGHT'],'worst straight','cost',True,7)
show(X[(X.how=='STRAIGHT')&(X.kind=='fill')],'worst straight fillers','cost',True,5)
show(X[X.dear&(X.cost<=0)],'worst dear buys','cost',True,7)
show(X[X.dear&(X.cost<=0)&(X.kind=='fill')],'worst dear fillers','vs_avg10',False,6)
X['gb']=X.peak_bid-X.cost
show(X[X.cost<=0],'worst give backs','peak_bid',False,8)
show(X[(X.cost<=0)&(X.kind=='fill')],'worst filler give backs','peak_bid',False,5)
show(X[X.cost>0],'best','cost',False,6)
D1=X.drop_duplicates('ev'); print(D1.groupby('kind').agg(ev=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),avg=('cost','mean')).round(2))
W=X.drop_duplicates('trade'); u=W[(W.cost<=0)]; print('losers: later rose 10% within 10 min of the sale',u.groupby('kind').after10.apply(lambda v:((v>=10).mean()*100).round(0)))
s=W[(W.how=='STRAIGHT')]; print('straight losers: best price inside first 30 s',(s.t_peak<=.5).mean().round(2)); print(s.groupby('kind')[['nifty60','prem60','vs_avg10','slip_pct','hold_min']].median().round(2)); 
w=W[W.cost>0]; print('winners low_bid quantiles by kind',w.groupby('kind').low_bid.quantile([.1,.25,.5]).unstack().round(1))
for k,g in W.groupby('kind'):
    for t in ('how',): print(k,(g.groupby('how').cost.agg(['size','sum','mean'])).round(1).to_string())
print(X.groupby('day').apply(lambda g:pd.Series({k:g[(g.kind==k)].drop_duplicates('ev').cost.sum() for k in ('fill','pb','ret')})).round(1).T.to_string())
# selling reason table
W['why0']=W.reason.str.replace(r'[\d.+-]+','',regex=True).str[:34]; print(W.groupby(['kind','why0']).cost.agg(['size','mean','sum']).query('size>=5').round(2).to_string())
