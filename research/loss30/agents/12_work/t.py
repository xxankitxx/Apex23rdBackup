import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd,time,json
pd.set_option('display.width',300,'display.max_columns',60,'display.max_rows',300,'display.max_colwidth',110)
F=L.facts(); M=[b for b in F.book.unique() if b[:3] in('n01','n02','n06')]; X=F[F.book.isin(M)&(F.period=='last30')].copy(); hm=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
X['tin']=X.t_in.map(hm); X['hold']=(X.t_out-X.t_in).round()
def path(r):
    D=L.B.day(r.day); k=D.ix[L.B.key(r)]; i=D.sec(r.t_in); o=D.sec(r.t_out); 
    f=lambda a:' '.join(f"{a[min(max(i+x,0),L.B.N-1)]:.1f}" for x in(-60,-30,-10,-3,0,5,10,20,30,60,120,300)); return f"      ask {f(D.ask[k])} | bid0 {D.bid[k,i]:.1f} | nifty {f(D.spot)} | out+: bid {D.bid[k,min(o+300,L.B.N-1)]:.1f}"
mg=lambda g:g.sort_values('cost').drop_duplicates(['day','rr','strike',])
print('sec -60 -30 -10 -3 0 5 10 20 30 60 120 300')
done=set()
for nm,g in(('STRAIGHT',X[X.how=='STRAIGHT']),('DEAR lost',X[X.dear&(X.cost<=0)]),('GAVE BACK',X[X.how.isin(['UP_5','UP_10'])])):
    print('##',nm)
    for b in ['MERGED']+sorted(M):
        h=g if b=='MERGED' else g[g.book==b]
        for r in mg(h).head(5 if b=='MERGED' else 5).itertuples():
            print(b[:4],r.book,r.day,r.tin,int(r.strike),r.rr,'dte',r.dte,'in',r.ask,'trig',r.trigger_ltp,'out',r.exit,'cost%.1f peak%.1f tpk%.1f hold%d'%(r.cost,r.peak_bid,r.t_peak,r.hold),'pr30 %.1f pr60 %.1f av10 %.1f slip %.2f ivr %s dearn %d a10 %.1f'%(r.prem30,r.prem60,r.vs_avg10,r.slip_pct,r.iv_rise,r.dear_n,r.after10),r.reason,'|',r.why[:90])
            if b=='MERGED': print(path(r))
X['u']=X.trade; U=X[X.book!='n01_ctl_price_ind']
print(U.groupby('dear').cost.agg(['size','mean',lambda v:(v<=0).mean()]).round(3))
S=U[U.how=='STRAIGHT']; print('straight: hold median',S.hold.median(),'share stopped',S.reason.str.contains('STOP|THESIS').mean(),'before cost loss mean',S.before_cost.mean(),'after10>5',(S.after10>5).mean(),'after10 med',S.after10.median(), 'expiry share',(S.dte==0).mean(),S[S.dte==0].cost.mean(),S[S.dte>0].cost.mean())
X.why.fillna('').groupby(X.book).first().pipe(print)
