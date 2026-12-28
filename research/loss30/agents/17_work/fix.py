import sys,numpy as np,pandas as pd
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
F=pd.read_pickle('x.pkl' if 0 else 'D:/ApexOptions/research/loss30/agents/17_work/x.pkl')
P=pd.Series(0,index=F.index,dtype=int); A={c:F[c].astype(float).values.copy() for c in('s_ltp','s_bid','s_ask','s_askq','s_age')}; off=np.full(len(F),9.)
pos={ix:n for n,ix in enumerate(F.index)}
for d,g in F.groupby('day'):
    D=L.B.day(d)
    for ix,r in zip(g.index,g.itertuples()):
        k=D.ix.get(L.B.key(r))
        if k is None or r.trig_t!=r.trig_t: continue
        i=D.sec(r.trig_t); best=None
        for o in(0,-1,1):
            j=i+o; b,a=D.bid[k,j],D.ask[k,j]
            sp=(a-b)/((a+b)/2)*100 if a+b>0 else 99
            e=abs(D.ltp[k,j]-r.trigger_ltp)/r.trigger_ltp*100+(min(1,abs(sp-r.w_spread)) if r.w_spread==r.w_spread else 0)+(.001*abs(o))
            if best is None or e<best[0]-1e-9: best=(e,o,j)
        e,o,j=best; n=pos[ix]; off[n]=o
        A['s_ltp'][n],A['s_bid'][n],A['s_ask'][n],A['s_askq'][n],A['s_age'][n]=D.ltp[k,j],D.bid[k,j],D.ask[k,j],D.askq[k,j],D.age[k,j]
        if j==i-1: pass
for c in A: F[c]=A[c]
F['off']=off
F['pay']=F.ask_rec.where(F.ask_rec>0,F.ask)
F['move']=(F.pay/F.s_ask-1)*100; F['gap']=(F.s_ask/F.trigger_ltp-1)*100; F['ltpmove']=(F.entry2/F.trigger_ltp-1)*100
F['volup']=F.iv_atm-F.iv_med; F['size']=F.qty/F.f_askq
F.to_pickle('D:/ApexOptions/research/loss30/agents/17_work/x.pkl')
print((abs(F.s_ltp-F.trigger_ltp)<.011).mean(),pd.Series(off).value_counts(normalize=True).to_dict())
print(F[['move','gap','ltpmove','slip_pct','spread_pct','fill_delay','prem60','vs_avg10','volup','size']].describe(percentiles=[.05,.5,.8,.95,.99]).round(2).T.to_string())
