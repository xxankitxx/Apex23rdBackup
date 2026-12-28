import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,pandas as pd,numpy as np
W='D:/ApexOptions/research/loss30/agents/05_work/'; V=pd.read_pickle(W+'V.pkl'); G=pd.read_pickle(W+'G2.pkl').merge(V[['trade','lag','gate']],on='trade',how='left'); pd.set_option('display.width',250,'display.max_columns',50)
G['tt']=G.trigger_t.fillna(G.t_in).round(); L3=G[G.period=='last30']; base=L3[(L3.book=='t28_gap')]
def near(a,b):   # rows of a with the same signal (side, trigger within 3 s) in b
    out=[]
    for r in a.itertuples():
        z=b[(b.day==r.day)&(b.rr==r.rr)&((b.tt-r.tt).abs()<=3)]; out.append(z.index[0] if len(z) else -1)
    return pd.Series(out,a.index)
for bk in ('t28_cheap','t28_nohigh','t28_req','t28_dur20','t28_cheapK','t28_d46'):
    x=L3[(L3.book==bk)]; m=near(x,base); k=x[m>=0]; b=base.loc[m[m>=0]]; ref=base[~base.index.isin(m[m>=0])]; new=x[m<0]; same=(k.strike.values==b.strike.values)
    print(f"\n{bk}: same signal {len(k)}, same contract {same.sum()}, other strike {(~same).sum()}; refused {len(ref)} lost {(ref.cost<=0).sum()} avg {ref.cost.mean():.2f} straight {(ref.how=='STRAIGHT').sum()}; own extra {len(new)} avg {new.cost.mean():.2f}")
    if same.any(): d=(k.ask.values/b.ask.values-1)*100; print('   same contract: price paid against t28_gap %.3f %%'%d[same].mean())
    f=lambda z:dict(n=len(z),slip=z.slip_pct.mean(),lag=z.lag.mean(),p60=z.prem60.mean(),p300=z.prem300.mean(),avg10=z.vs_avg10.mean(),pos10=z.pos10.mean(),dear=z.dear.mean(),dip60=z.dip60.mean(),cost=z.cost.mean())
    print(pd.DataFrame({'kept':f(k),'refused':f(ref),'extra':f(new)}).round(2).T.to_string())
    if (~same).any():
        a,c=k[~same],b[~same]; print('   other strike: own ask',a.ask.mean().round(1),'gap ask',c.ask.mean().round(1),'| own fair-price lag',a.lag.mean().round(2),'gap',c.lag.mean().round(2),'| own better',(a.cost.values>c.cost.values).sum(),'| own',a.cost.mean().round(2),'gap',c.cost.mean().round(2),'| lost',(a.cost<=0).sum(),(c.cost<=0).sum(),'| dip60',a.dip60.mean().round(2),c.dip60.mean().round(2),'days',a.day.nunique(),'delta',a.delta.abs().mean().round(2),c.delta.abs().mean().round(2))
# five dearness measures: which one costs money, all distinct trades last30
U=L3[L3.book!='random_entry'].sort_values('book').drop_duplicates('trade'); lim=dict(prem60=None,vs_avg10=None,slip_pct=None,spread_pct=None,iv_rise=None,lag=None)
print('\nworst fifth of each dearness measure (within kind) against the rest')
for m in lim:
    s=-1 if m=='lag' else 1; r=(s*U[m]).groupby(U.kind).rank(pct=True)>.8; ok=U[m].notna()
    o=[]
    for nm,q in (('all',U.day==U.day),('odd',U.day.isin(L.L30[::2])),('even',U.day.isin(L.L30[1::2]))): o.append(f"{nm}: dear {U.cost[r&ok&q].mean():+.2f} rest {U.cost[~r&ok&q].mean():+.2f}")
    print(m,int((r&ok).sum()),'lost',int((U.cost[r&ok]<=0).sum()),'winners',int((U.cost[r&ok]>0).sum()),'|',' | '.join(o))
R=L3[L3.book=='random_entry']; print('random_entry lag worst fifth',R.cost[R.lag<R.lag.quantile(.2)].mean().round(2),'rest',R.cost[R.lag>=R.lag.quantile(.2)].mean().round(2))
# live pair with helpers
P=['apex_edge','orb_right']; E=[d for d in L.E16 if d>='2026-10-29']; rows=[]; base_={}
for nm,ds in (('last30',L.L30),('early9',E)):
    b0=L.acct(P,ds); base_[nm]=b0; print(nm,L.show(b0))
    for h in ('t28_gap','t28_req','t28_cheapK','random_entry'):
        a=L.acct(P+[h],ds); s=L.show(a); add=[t for t in a['trades'] if t['book']==h]; c=np.array([t['cost'] for t in add]); z=(a['days']-b0['days'])
        print(nm,h,{k:s[k] for k in('losing_days','trades','lost','avg_trade','avg_day','without_best3','worst_day','rs_fresh_lakh_each_day')},'| helper trades',len(c),'lost',(c<=0).sum(),'avg',c.mean().round(2),'| gain odd',z.values[::2].mean().round(2),'even',z.values[1::2].mean().round(2),L.luck(a['days'],b0['days']))
        for d in ds: rows.append(('8 help pair',h,'apex_edge>orb_right',d,round(b0['days'][d],3),round(a['days'][d],3),sum(t['day']==d for t in add)))
pd.DataFrame(rows,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(W+'rules_p.csv',index=False)
# overlap with the live Pullback: t28_gap signals the live book also bought / refused
F=L.facts(); A=F[(F.book=='apex_edge')]
for p,g in G[G.book=='t28_gap'].groupby('period'):
    a=A[A.period==p].copy(); a['tt']=a.t_in.round(); m=near(g,a); m=m>=0
    print(p,'t28_gap also bought by apex_edge',m.sum(),'lost',(g.cost[m]<=0).sum(),'avg',g.cost[m].mean().round(2),'| not',(~m).sum(),'lost',(g.cost[~m]<=0).sum(),'avg',g.cost[~m].mean().round(2)); print(g.groupby([m,'kind']).cost.agg(['size','mean']).round(2).T.to_string())
