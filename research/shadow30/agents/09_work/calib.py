"""Does the rebuild act like the live books? Moneyness of live strikes against the forward; signals matched; tape rebuild against its own minute bars."""
from lib import *
T=Q.t30(); sp=spots(); bd=bands(sp); A={k:[] for k in('sq','rv','nb','ch')}; rents=[]; Mi={k:[] for k in A}; mon=[]; days=B.days()
for d in days:
    S=Tape(d); m=Mins.fromtape(S)
    for r in T[(T.day==d)&T.book.isin(['sq_expand','rev_fbreak','noise_brk','itm_vw'])].itertuples():
        i=S.D.sec(r.t_in)-900; sg=1 if r.rr=='CE' else -1; mon.append((r.book,S.dte0,sg*(S.fwd(i)-r.strike)))
    for U,O in((S,A),(m,Mi)):
        z=S.dte0; O['sq']+=seq(U,sq_sig(U),sqx(z),M['sq'][z]); O['nb']+=nb_run(U,bd.get(d))
        if not z: O['ch']+=seq(U,ch_sig(U),LADN,M['nb'][0])
        if not z: O['rv']+=seq(U,rv_sig(U),RVX,M['rv'][0],cool=300,cap=6)
mon=pd.DataFrame(mon,columns=['b','exp','m']); print(mon.groupby(['b','exp']).m.median().round(0))
for k,b,first in(('sq','sq_expand','2026-11-17'),('rv','rev_fbreak','2026-11-17'),('nb','noise_brk','2026-12-02'),('ch','ch_break','2026-11-19')):
    a,m=frame(A[k]),frame(Mi[k]); L=T[T.book==b]; hit=0; w=[]
    for r in L.itertuples():
        D0=pd.Timestamp(r.day+' 09:15').timestamp()-19800; t=r.t_in-D0; q=a[(a.day==r.day)&(a.sg==(1 if r.rr=='CE' else -1))&((a.t_in-t).abs()<=120)]
        if len(q): hit+=1; w.append((r.cost,q.cost.iloc[0]))
    w=np.array(w); print('\n',b,'live',len(L),'found in rebuild',hit,'same-trade avg live/rebuild',w.mean(0).round(2),'corr',np.corrcoef(w.T)[0,1].round(2) if len(w)>2 else '')
    for n,x in(('tape rebuild, live days',a[a.day>=first]),('tape rebuild, all 46',a),('same from minute bars, 46',m)): print('  ',n,'no strike',x.attrs.get('nostrike'),{q:float(v) if isinstance(v,float) else v for q,v in Q.card(x).items()})
