from lib import *
A=pd.read_pickle('A.pkl'); A=A[A.day>='2026-11-12']; s=pd.read_pickle('sig.pkl'); U=A.drop_duplicates('trade'); n=A.groupby('trade').book.nunique()
f=lambda t:pd.to_datetime(t+19800,unit='s').strftime('%H:%M:%S')
W=[('2026-12-22','13:46:14'),('2026-12-22','11:20:08'),('2026-12-22','10:26:33'),('2026-11-23','10:05:58'),('2026-12-21','09:59:36'),('2026-12-01','14:21:13'),('2026-11-23','14:34:36'),('2026-12-15','10:52:18'),('2026-12-01','10:01:58'),('2026-12-08','13:37:36'),('2026-12-23','10:22:22'),('2026-11-27','11:38:55'),('2026-12-21','10:09:48'),('2026-12-22','14:30:41')]
U=U.assign(tm=U.t_in.map(f))
for d in sorted({w[0] for w in W}):
    D=L.B.day(d)
    for r in U[(U.day==d)&U.tm.isin([w[1] for w in W if w[0]==d])].drop_duplicates('tm').itertuples():
        k=D.ix[r.key]; a=D.sec(r.t_in); z=D.sec(r.t_out); up=1 if r.rr=='CE' else -1
        print(f"\n{d} {r.tm} {r.src} {r.rr} {int(r.strike)} accounts {n[r.trade]} ask {r.ask} cost {r.cost:.1f} sold {f(r.t_out)} dear_n {r.dear_n} why {str(r.why)[:90]}")
        print('  ask  ',{o:round(float(D.ask[k,a+o]),2) for o in(-300,-120,-60,-30,-10,-5,-2,0,2,5,10,30,60,120,300) if a+o<L.B.N})
        print('  bid  ',{o:round(float(D.bid[k,a+o]),2) for o in(0,2,5,10,20,30,60,120,300)}); print('  nifty in favour',{o:round(float((D.spot[a+o]-D.spot[a])*up),1) for o in(-300,-120,-60,-30,-10,-5,0,5,10,30,60,120,300)})
        q=s[(s.trade==r.trade)&(s.event=='rule_block')]; print('  refused by',{a_:w[:70] for a_,w in q.drop_duplicates('acct')[['acct','why']].values})
print('\nCHECKS on distinct account trades and on all distinct book trades (n, lost, avg, sum, big winners >=15 lost)')
F=L.facts(); F=F[(F.period=='last30')].drop_duplicates('trade'); E=L.facts(); E=E[E.period=='early16'].drop_duplicates('trade')
C={'prem60>=10':lambda x:x.prem60>=10,'prem60>=20':lambda x:x.prem60>=20,'vs_avg10>=30':lambda x:x.vs_avg10>=30,'ask<50':lambda x:x.ask<50,'prem60<0':lambda x:x.prem60<0,'nifty60 against (<0)':lambda x:x.nifty60<0,'slip>=2':lambda x:x.slip_pct>=2,'dear_n>=3':lambda x:x.dear_n>=3,'dear_n>=4':lambda x:x.dear_n>=4,'pos10>=.95':lambda x:x.pos10>=.95}
for nm,c in C.items():
    o=[]
    for X in (U,F,E): v=X[c(X)].cost; w=X[~c(X)].cost; o.append(f"{len(v)}: {int((v<=0).sum())} lost {v.mean():+.2f} (rest {w.mean():+.2f}) big {int((v>=15).sum())} days {X[c(X)].day.nunique()}")
    print(nm,' | '.join(o))
