from sim import *
T=B.trades()
for n in('c20_9y','ts_c20_9y'):
    for ex in(True,False):
        for l in('before','from'):
            z=T[(T.book==n)&((T.dte==0)==ex)&((T.day<'2026-11-21') if l=='before' else (T.day>='2026-11-21'))]
            print(n,'EXP' if ex else 'OTH',l,'21 Nov n',len(z),'days',z.day.nunique(),'net %.0f'%z.net.sum(),[(a,(z.peak_bid>=a).sum(),((z.peak_bid>=a)&(z.net<=0)).sum()) for a in(5,10,15)])
L=fam(); L=L[L.dte==0]; e=L[L.book.isin(['c20_9e','c20_9h'])&L.reason.str.contains('EXP_TRAIL|HALF')]
F=pd.read_pickle('D:/ApexOptions/research/books25dec/agents/10_work/floors.pkl'); u=F[F.why.str.contains('EXP_TR|HALF')&(F.day>='2026-11-21')]; print('e/h records: n',len(u),'recorded floor missing',u.floor.isna().sum(),'recorded kind',u.kind.value_counts(dropna=False).to_dict())
# e and h real worst cuts against c20_9x same buy
A=T[T.book=='c20_9x']
for b in('c20_9e','fx_c20_9y'):
    for r in T[(T.book==b)&(T.dte==0)].itertuples():
        z=A[(A.day==r.day)&(A.strike==r.strike)&(A.rr==r.rr)&((A.t_in-r.t_in).abs()<=3)]
        if len(z) and z.iloc[0].net-r.net>38: import time; print(b,r.day,time.strftime('%H:%M:%S',time.gmtime(r.t_in+19800)),r.rr,r.strike,'buy',r.entry,'sold',r.exit,round(r.net,1),'| 9x sold',z.iloc[0].exit,round(z.iloc[0].net,1))
