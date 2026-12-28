import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
B=L.B; Y=pd.read_pickle('D:/ApexOptions/research/loss30/agents/09_work/feat.pkl'); Y=Y[(Y.period=='last30')&(Y.book!='random_entry')]; Y['cap']=(Y.ask/Y.trigger_ltp-1)*100; seen=set()
Y['dearness']=Y[['expl60','cap','vs_avg10','prem60']].rank(pct=True).mean(axis=1); Y['gb']=np.where((Y.cost<=0)&(Y.peak_bid>=5),Y.peak_bid-Y.cost,-1)
G=[['adv_expand'],['ch_break'],['sq_expand'],['rev_fbreak'],['noise_brk','ec_noise_brk'],['itm_vw'],['summit_turn']]
def tl(r):
    D=B.day(r.day); k=D.ix[f"NIFTY|OPT|{r.expiry}|{int(r.strike)}|{r.rr}"]; i,z=int(r.i),int(r.z); sg=1 if r.rr=='CE' else -1; sp=pd.Series(D.spot).ffill().values; b=pd.Series(D.bid[k]).ffill().values
    a=lambda s:f"{sg*(sp[min(i+s,B.N-1)]-sp[i]):+.0f}/{(b[min(i+s,B.N-1)]/r.ask-1)*100:+.1f}"
    cr=np.flatnonzero(b[i:z+1]<=r.ask*.95); f5=int(cr[0]) if len(cr) else -1
    return ' '.join(a(s) for s in (-60,-30,-10,-3,3,10,30,60,120,300))+f" | -5% at {f5}s"
for g in G:
    t=Y[Y.book.isin(g)].drop_duplicates('trade'); print('\n#####',g)
    for nm,q in (('STRAIGHT',t[t.how=='STRAIGHT'].nsmallest(5,'cost')),('DEAR (lost)',t[t.cost<=0].nlargest(5,'dearness')),('GAVE BACK',t[t.gb>0].nlargest(5,'gb'))):
        print('--',nm)
        for r in q.itertuples():
            tm=pd.to_datetime(r.t_in+19800,unit='s').strftime('%H:%M:%S')
            print(f"{r.day[5:]} {tm} {int(r.strike)}{r.rr} {r.ask:.2f} pk {r.peak_bid:+.1f}@{r.t_peak:.1f}m -> {r.cost:+.1f} in {r.hold_min:.1f}m {r.reason[:14] if isinstance(r.reason,str) else ''} | unexpl60 {r.expl60:+.1f} cap {r.cap:+.2f} prem60 {r.prem60:+.0f} avg10 {r.vs_avg10:+.0f} iv {r.iv_rise:+.2f} run15 {r.run15:.0f} after10 {r.after10:+.0f} | N/opt% -60 -30 -10 -3 3 10 30 60 120 300s: {tl(r)} | {str(r.why)[:80]}")
