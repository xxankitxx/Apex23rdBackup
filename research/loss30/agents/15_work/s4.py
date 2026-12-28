from lib import *
A=pd.read_pickle('A.pkl'); A=A[A.day>='2026-11-12']; _,B=load(); s=pd.read_pickle('sig.pkl')
print('RULE EFFECT: same signals, no refusals (listed first = the one the account took) vs actual, trades that differ'); O=[]
for a,q in s.groupby('acct'):
    act=A[A.book==a]; at=set(act.trade.map(str)+act.src); e=q[q.event=='entry'].drop_duplicates('i')
    u=q.assign(p=(q.event!='entry').astype(int)).sort_values(['t','p']).drop_duplicates('i'); u['ts']=u.t.round(0); u=u.sort_values(['ts','p','t']); T=[]
    for d,g in u.groupby('day'):
        free=-1
        for r in g.itertuples():
            if r.t<free: continue
            T.append((r.i,r.cost,r.trade)); free=r.z
    T=pd.DataFrame(T,columns='i cost trade'.split()); A1=set(e.trade); T1=set(T.trade); on=e[~e.trade.isin(T1)].drop_duplicates('trade'); lo=T[~T.trade.isin(A1)].drop_duplicates('trade')
    O.append(dict(acct=a,only_because_refused=len(on),lost=int((on.cost<=0).sum()),sum=on.cost.sum(),given_up=len(lo),gu_lost=int((lo.cost<=0).sum()),gu_sum=lo.cost.sum(),rule_net=on.cost.sum()-lo.cost.sum()))
O=pd.DataFrame(O).round(1); O.to_csv('ruleeffect.csv',index=False); print(O.to_string(index=False))
U=A.drop_duplicates('trade'); l=U[U.cost<=0]; n=A.groupby('trade').book.nunique()
print('\nDISTINCT trades in accounts',len(U),'lost',len(l),l.how.value_counts().to_dict(),'costs only',int(l.costs_only.sum())); print(U.groupby('dear').cost.agg(['size','mean',lambda v:(v<=0).sum()]))
print(U.groupby('src').agg(n=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),avg=('cost','mean'),dear=('dear','sum')).round(2).sort_values('n').to_string())
f=lambda t:pd.to_datetime(t+19800,unit='s').strftime('%H:%M:%S')
C='day tm out src rr strike ask cost peak_bid t_peak hold_min prem60 vs_avg10 slip_pct spread_pct nifty60 pos10 dip60 after10 dear_n reason naccts'.split()
U=U.assign(tm=U.t_in.map(f),out=U.t_out.map(f),naccts=U.trade.map(n)); 
for nm,z in (('STRAIGHT',U[(U.how=='STRAIGHT')].nsmallest(9,'cost')),('DEAR LOST',U[U.dear&(U.cost<=0)].nsmallest(9,'cost')),('GAVE BACK',U[(U.how=='UP_10')].nsmallest(9,'cost')),('DEAR WON',U[U.dear].nlargest(6,'cost'))): print('\n',nm); print(z[C].round(2).to_string(index=False))
P=pd.DataFrame({a:money(A[A.book==a],L.L30) for a in ('conductor_candidate','conductor_v1','conductor_m','conductor','conductor_av','conductor_rg','conductor_four','conductor_nd','conductor_g4')}); p=L.acct(['apex_edge','orb_right'])['days']; P['pair_right']=p; P['c20_9y']=L.acct(['c20_9y'])['days']; print(P.round(0).to_string())
x=A[(A.book.isin(['conductor_av','conductor_rg']))&(A.day=='2026-12-08')].sort_values(['book','t_in']); print(x.assign(tm=x.t_in.map(f),out=x.t_out.map(f))[['book','tm','out','src','rr','strike','cost']].to_string())
