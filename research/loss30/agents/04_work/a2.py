import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np, time
B=L.B; f=pd.read_pickle('D:/ApexOptions/research/loss30/agents/04_work/fam.pkl'); f=f[f.period=='last30']; u=f.sort_values('o').drop_duplicates('buy')
hh=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
S=u[u.how=='STRAIGHT'].nsmallest(9,'cost').assign(k='STRAIGHT'); D=u[(u.cost<0)].nlargest(6,'prem60').assign(k='DEAR60'); D2=u[(u.cost<0)&u.dear].nsmallest(6,'cost').assign(k='DEARFLAG'); G=u[(u.cost<0)].nlargest(7,'peak_bid').assign(k='GAVEBACK')
for r in pd.concat([S,D,D2,G]).itertuples():
    D=B.day(r.day); k=D.ix[B.key(r)]; i=D.sec(r.t_in); d=1 if r.rr=='CE' else -1; e=D.ask[k,i]
    a=f[f.buy==r.buy]; print(f"\n{r.k} {r.day} {hh(r.t_in)} dte{r.dte} {int(r.strike)}{r.rr} ask {e:.2f} bid {D.bid[k,i]:.2f} trig {r.trigger_ltp} delay {r.fill_delay} cost {r.cost:.1f} peak {r.peak_bid:.1f}@{r.t_peak:.1f}m hold {r.hold_min:.1f} after10 {r.after10} dear_n {r.dear_n} prem30/60/120/300 {r.prem30:.1f}/{r.prem60:.1f}/{r.prem120:.1f}/{r.prem300:.1f} pos10 {r.pos10} va10 {r.vs_avg10:.1f} slip {r.slip_pct:.2f} spr {r.spread_pct:.2f} ivr {r.iv_rise} | {r.why[:150]} | {r.reason[:60]}")
    print('   other sales:',', '.join(f"{x.book[-9:]} {x.cost:.1f}@{hh(x.t_out)[:5]}" for x in a.itertuples()))
    w=[-600,-300,-120,-60,-30,-15,-5,0,5,15,30,60,120,300,600,1200]; print('   nifty*side',' '.join(f"{o}:{(D.spot[i+o]-D.spot[i])*d:+.0f}" for o in w if 900<=i+o<B.N)); print('   option %',' '.join(f"{o}:{(D.ltp[k,i+o]/e-1)*100:+.0f}" for o in w if 900<=i+o<B.N))
