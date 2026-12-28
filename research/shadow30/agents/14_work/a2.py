from lib14 import *
t=pd.read_pickle('t30.pkl'); s=pd.read_pickle('sig.pkl'); rng=np.random.default_rng(3)
own={'conductor_sl':'side lock','conductor_wp60':'whipsaw','conductor_g1':'R-023','conductor_g2':'R-024','conductor_g3':'R-025','conductor_g4':'R-026'}
def dd(q):
    q=q.sort_values('t'); q=q.drop_duplicates('i'); keep=[];last={}
    for r in q.itertuples():
        k=(r.day,r.key)
        if k in last and r.t-last[k]<10: keep.append(False)
        else: keep.append(True)
        last[k]=r.t
    return q[keep]
print('REFUSAL AGAINST RANDOM: refused set mean, chance that a random set of that size (same days, same number per day) is as bad')
for a,w in own.items():
    q=s[s.acct==a]; e=q[q.event=='entry']; r=dd(q[(q.event=='rule_block')&q.why.astype(str).str.contains(w)&~q.i.isin(e.i)])
    u=pd.concat([e.assign(z=0),r.assign(z=1)]).dropna(subset='cost'); obs=u[u.z==1].cost.mean(); n=int(u.z.sum())
    m1=np.array([rng.choice(u.cost.values,n,False).mean() for _ in range(5000)])
    G=[(g.cost.values,int(g.z.sum())) for _,g in u.groupby('day') if g.z.sum()]
    m2=np.array([sum(rng.choice(c,k,False).sum() for c,k in G)/n for _ in range(5000)])
    big=u[u.cost>=15]; print(a,'refused',n,'on',u[u.z==1].day.nunique(),'days, lost',int((u[u.z==1].cost<=0).sum()),'winners lost',int((u[u.z==1].cost>0).sum()),'mean %.2f'%obs,'| admitted',len(e),'mean %.2f'%e.cost.mean(),'| P any day %.3f'%(m1<=obs).mean(),'P within day %.3f'%(m2<=obs).mean(),'| wins>=15%% refused %d of %d'%(big.z.sum(),len(big)))
def tt(a,ds=None):
    x=t[t.book==a]; return x if ds is None else x[x.day.isin(ds)]
rows=[]; M=tt('conductor_m'); dm=set(Q.L30[Q.L30.index('2026-11-17'):])
print('\nACCOUNT AGAINST conductor_m, all days both existed (no-trade day = 0)')
mk=set(zip(M.day,M.key,M.t_in.round()))
for a in A:
    if a=='conductor_m':continue
    x=tt(a,dm); j=Q.judge(M,x) ; k=set(zip(x.day,x.key,x.t_in.round()))
    both=len(k&mk); print(f"{a:20s} trades {len(x):4d} same as m {both:4d} | day gain {j['day_gain']:+.2f} {j['range90']} odd {j['odd']:+.2f} even {j['even']:+.2f} w/o best {j['gain_without_best_day']:+.2f} better {j['days_better']} worse {j['days_worse']} | day avg {Q.daily(x).reindex(sorted(dm)).fillna(0).mean():+.2f} losing days {(Q.daily(x)<=0).sum()}/{x.day.nunique()}")
    od=Q.daily(M).reindex(Q.L30).fillna(0); nd=Q.daily(x).reindex(Q.L30).fillna(0)
    for d in Q.L30:
        ch=len({z for z in k^mk if z[0]==d}); rows.append(('AUDIT_existing_account_vs_conductor_m','as_run',a,d,round(od[d],4) if d in dm else 0,round(nd[d],4) if d in dm else 0,ch))
pd.DataFrame(rows,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv('rules_audit.csv',index=False)
print('m itself day avg',Q.daily(M).mean(), (Q.daily(M)<=0).sum())
print('\nMONEY ON COMMON DAYS 17 Nov..24 Dec, before 24 where missing')
D=pd.DataFrame({a:Q.daily(tt(a)).reindex(sorted(dm)) for a in A+['apex_edge','spot_orb45','c20_9y','ts_c20_9y','random_entry']}); D.to_pickle('daily.pkl'); print(D.T.round(0).to_string())
print('\nbefore costs: mean of ret (book price, no cost) vs cost');
for a in A: x=tt(a); print(a,len(x),'gross %.2f'%x.ret.mean(),'cost %.2f'%x.cost.mean(),'spread %.2f'%x.spread_pct.mean(), 'best2 share', round(x.cost.nlargest(2).sum(),0),'sum',round(x.cost.sum(),0),'best day',Q.daily(x).idxmax(),round(Q.daily(x).max(),0))
