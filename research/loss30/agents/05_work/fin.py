import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,pandas as pd,numpy as np
W='D:/ApexOptions/research/loss30/agents/05_work/'; pd.set_option('display.width',250,'display.max_columns',50)
J=pd.read_csv(W+'judge.csv'); print(J[(J.kind=='all')&(J.book=='t28_gap')|((J.kind=='all')&J.idea.str.startswith('4'))].drop(columns=['added_lost','added_avg','e_added','lo','hi']).to_string(index=False))
D=pd.read_pickle(W+'D.pkl'); s=D.rr.map({'CE':1,'PE':-1}); D['n60']=D.nifty60; U=D[D.period=='last30']
D['setup']=D.day+D.rr+D.t_in.round().astype(str)
print('one signal counted once:',D[D.period=='last30'].drop_duplicates('setup').groupby('kind').cost.agg(['size',lambda v:(v<=0).sum(),'mean']).round(2).to_string())
for k,x in U.groupby('kind'):
    t=x[x.how=='STRAIGHT']; w=x[x.how=='WON']; print(k,'straight',len(t),'median hold min',t.hold_min.median(),'under 60 s',(t.hold_min<1).sum(),'| Nifty going against in the 60 s before: straight %.0f%% winners %.0f%%'%(100*(t.n60<0).mean(),100*(w.n60<0).mean()),'| best price in the 10 min after the sale above cost price',((t.after10>0).mean()*100).round(),'% ; over +10 %',((t.after10>10).mean()*100).round(),'dear',t.dear.sum(),'of',len(t),'dear winners',w.dear.sum(),'of',len(w))
for p,x in D.groupby('period'):
    print(p,'dear lost',(x[x.dear].cost<=0).sum(),'of',x.dear.sum(),x[x.dear].cost.mean().round(2),'fair lost',(x[~x.dear].cost<=0).sum(),'of',(~x.dear).sum(),x[~x.dear].cost.mean().round(2))
    for k,y in x.groupby('kind'):
        r=y.vs_avg10.rank(pct=True)>.8; r2=y.spread_pct.rank(pct=True)>.8; print('  ',k,'above own 10-min avg, top fifth: n',r.sum(),'from',y.vs_avg10[r].min(),'avg',y.cost[r].mean().round(2),'lost',(y.cost[r]<=0).sum(),'rest',y.cost[~r].mean().round(2),'lost %.0f%%'%(100*(y.cost[~r]<=0).mean()),'days',y.day[r].nunique(),'| spread top',y.cost[r2].mean().round(2),'rest',y.cost[~r2].mean().round(2),'| dear',y.cost[y.dear].mean().round(2),'not',y.cost[~y.dear].mean().round(2))
F=L.facts(); R=F[F.book=='random_entry']; r=R.vs_avg10.rank(pct=True)>.8; print('random_entry top fifth',R.cost[r].mean().round(2),'rest',R.cost[~r].mean().round(2))
T=pd.concat([pd.read_csv(W+'rules_t.csv'),pd.read_csv(W+'rules_p.csv')]); T.to_csv(W+'rules.csv',index=False); print('rules',len(T),T.groupby(['idea','setting']).ngroups)
G=pd.read_pickle(W+'G.pkl'); G=G[G.period=='last30']; V=dict(t28_gap=('KEEP (base)','none; it is the base'),t28_nohigh=('STOP','refuse if within 2% of 5-min high (paper.py:837)'),t28_req=('KEEP','refuse if +10% needs more than the 15-min range (paper.py:844)'),t28_cheap=('STOP','both checks of nohigh and req'),t28_cheapK=('STOP','strike chooser, expiry only (paper.py:779); never refuses'),t28_d46=('STOP','none; other strike'),t28_dur20=('KEEP (an account reads it)','move must take 20 min; not a price check'),t28_core=('STOP','none; dur20 + other strike'),t28_all=('STOP','none; dur20 + other strike'))
rows=[]
for b,x in G.groupby('book'):
    j=J[(J.book==b)&(J.kind=='all')&(J.idea=='4 decay')&(J.set==.5)].iloc[0]
    rows.append(dict(book=b,trades=len(x),lost=(x.cost<=0).sum(),straight=(x.how=='STRAIGHT').sum(),gave_back=(x.how=='UP_10').sum(),dear_lost=((x.cost<=0)&x.dear).sum(),why_straight='Nifty kept going against it at once; nothing in the record at the buy separates these from winners',why_dear='retest bought after the option had already risen; no fair-price limit',entry_check_today=V[b][1],best_change='none that holds; decay check at 0.5 is the best lead and edge_gate_trail already runs it',effect=f"day {j.day:+.2f} (odd {j.odd:+.2f} even {j.even:+.2f} early {j.early:+.2f}); drops {j.chg:.0f} trades, {j.winlost:.0f} winners; random as good {100*j['rand']:.0f} in 100",verdict=V[b][0]))
B=pd.DataFrame(rows); B.to_csv(W+'books.csv',index=False); print(B.drop(columns=['why_straight','why_dear','entry_check_today','best_change']).to_string())
