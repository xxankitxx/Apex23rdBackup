from lib24 import *
F=L.facts(); F=F[F.day.isin(L.L30)]; pd.set_option('display.width',260); E=set(X.index[X.E==1])
c='day t_in rr strike ask bid cost how prem60 prem300 vs_avg10 spread_pct iv_rise peak_bid t_peak low_bid hold_min reason'.split()
def sec(g):
    for r in g.itertuples():
        D=L.B.day(r.day); i=D.sec(r.t_in); j=D.sec(r.t_out); k=D.ix[L.B.key(r)]; m=max(0,min(374,(i-900)//60-1)); s=1 if r.rr=='CE' else -1; q=lambda t:f"{D.bid[k,min(i+t,L.B.N-1)]/D.ask[k,i]*100-100:+.1f}/{(D.spot[min(i+t,L.B.N-1)]-D.spot[i])*s:+.0f}"
        o=[n for n in F[(F.day==r.day)&(F.strike==r.strike)&(F.rr==r.rr)&((F.t_in-r.t_in).abs()<=5)].book if not isacct(n)]
        tm=lambda t:pd.Timestamp(t+19800,unit='s').strftime('%H:%M:%S'); mt=np.nanmax(D.bid[k,i:min(i+3600,L.B.N)])/D.ask[k,i]*100-100
        print(f"{r.day[5:]} {tm(r.t_in)}-{tm(r.t_out)} {int(r.strike)}{r.rr} paid {r.ask} {r.cost:+.1f}% {r.how} [{r.reason}] up60s {r.prem60:.1f}% over10min {r.vs_avg10:.1f}% spread {r.spread_pct:.2f} best {r.peak_bid:.1f}% at {r.t_peak:.1f}m | bid%/Nifty after 10s {q(10)} 30s {q(30)} 60s {q(60)} 180s {q(180)} | best bid next hour {mt:+.0f}% | one-way {TR[r.day][0][m]:.2f} range/usual {TR[r.day][1][m]/RM.at[r.day,m]:.2f} | {len(o)} books")
Z=F[(F.book=='c20_9y')&F.day.isin(E)]; print('Leader on expiry days by day'); print(Z.groupby('day').agg(n=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),straight=('how',lambda v:(v=='STRAIGHT').sum()),avg=('cost','mean'),day=('cost',lambda v:((1+v/100).prod()-1)*100)).round(2))
print('without its best two trades each', {d:round(g.cost.sort_values()[:-2].mean(),2) for d,g in Z.groupby('day')}); print('best trades',Z.nlargest(8,'cost')[['day','cost','minute']].round(1).values.tolist())
P=F[F.book.isin(['apex_edge'])]; print('pullback expiry/normal'); print(P.assign(E=P.day.isin(E)).groupby('E').cost.agg(['size',lambda v:(v<=0).sum(),'mean']).round(2))
print('\nLEADER worst five straight, expiry'); sec(Z[Z.how=='STRAIGHT'].nsmallest(5,'cost')); print('\nLEADER worst five dear, expiry'); sec(Z[Z.dear&(Z.cost<=0)].nsmallest(5,'cost')); print('\nLEADER five give-backs, expiry'); sec(Z[(Z.cost<=0)].nlargest(5,'peak_bid')); print('\nLEADER best five, expiry'); sec(Z.nlargest(5,'cost'))
N=F[(F.book=='c20_9y')&~F.day.isin(E)]; print('\nLEADER worst five other days'); sec(N.nsmallest(5,'cost'))
print('\nPAIR losers on one-way starts after 10:00 / two-way'); Q=pd.concat([F[F.book=='apex_edge'],F[F.book=='spot_orb45']]); Q=Q[Q.minute>=45]; print(Q.assign(k=Q.day.map(X.W45k)).groupby(['book','k']).cost.agg(['size',lambda v:(v<=0).sum(),'mean']).round(2))
