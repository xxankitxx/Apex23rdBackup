from lib import *
r=pd.concat([pd.read_csv(f'rules_{x}.csv') for x in('spike','fs','turn','last1')]); r.to_csv('rules.csv',index=False)
print(r.groupby(['idea','setting','book']).agg(n=('day','size'),old=('old_day_pct','mean'),new=('new_day_pct','mean'),ch=('changed_trades','sum'),cd=('changed_trades',lambda v:(v>0).sum())).round(2).to_string())
a=pd.read_pickle('own30.pkl'); k=lambda b:set(zip(a[a.book==b].day,a[a.book==b].t_in.round(0),a[a.book==b].strike,a[a.book==b].rr))
print('r002 same buys as fade_switch',len(k('fade_switch_r002')&k('fade_switch')),len(k('fade_switch_r002')))
E=pd.concat([a,pd.read_pickle('ownE.pkl')]); s=(E.t_in+19800)%86400; e=(E.t_out+19800)%86400
h=lambda H,M,S=0:H*3600+M*60+S
bad=((E.day=='2026-11-13')&(s<h(12,23))&(e>h(11,30)))|((E.day=='2026-12-24')&(((s<h(12,50,33))&(e>h(12,33,28)))|((s<h(14,50,31))&(e>h(14,48,6)))))
print('trades through a feed fault'); print(E[bad].groupby('book').cost.agg(['size','sum']).round(1))
print('avg without them',E[~bad&E.day.isin(Q.L30)].groupby('book').cost.mean().round(2).to_dict())
f=E[E.book=='fade_switch']; hr=f.groupby(f.day.isin(Q.L30)).cost
for nm,x in(('30',a[a.book=='fade_switch']),): 
    m=x.exit/x.entry; print('gross record',round(x.gross.mean(),2),'se',round(x.gross.std()/len(x)**.5,2),'ask-bid no charges',round((x.cost+.3).mean(),2))
for b in('futures_only','m2.0_s0.5','random_entry','premium_momentum','straddle_spike','apex_edge','spot_orb45'):
    x=Q.t30(); x=x[x.book==b]; print(b,len(x),'hold median',round(x.hold_min.median(),1),'gross',round(x.ret.mean(),2),'cost',round(x.cost.mean(),2),x.reason.str.extract(r'^([A-Z0-9\-_]+)')[0].value_counts().head(5).to_dict())
