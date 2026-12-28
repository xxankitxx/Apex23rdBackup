import sys,numpy as np,pandas as pd
F=pd.read_pickle('D:/ApexOptions/research/loss30/agents/17_work/x.pkl'); pd.set_option('display.width',230); pd.set_option('display.max_columns',40)
B=set(F.book.unique()); acc={b for b in B if b.startswith('conductor') or b.startswith('trial_')}
dom={b for b in B if b.startswith(('m1.','m2.','gap3','gap5'))}|{'futures_only','RAW'}
y={b for b in B if b.endswith('c20_9y') and b not in acc}; x={'c20_9x','c20_9t','c20_9v','c20_9e','c20_9h','c20_9s','c20_9x_r002','c20_9x_r004'}; der={'noise_brk','ec_noise_brk','itm_vw','thr_hw','thr_sis','ch_break','orbfade','fade20','fade60','fade60x','fade3x'}
own={'adv_expand','sq_expand','rev_fbreak','summit_turn','mem_brk'}; coun=y|x|der|own|{'c20_8x'}
gen={b for b in B if b.startswith(('n01','n02','n06','s01','s03','p02','p05'))}; t28={b for b in B if b.startswith('t28_') or b.startswith('lvl_trail_r')}
gt={'apex_edge','edge_gate_only','edge_gate_trail','edge_breakout'}
rows=[]
Y=lambda c,t='yes':t if c else 'no'
for b in sorted(B|{'mem_brk','conductor_pl'}):
    a=b in acc or b=='conductor_pl'
    fam='account' if a else 'leader (c20_9y)' if b in y else 'leader (older)' if b in x|{'c20_8x'} else 'built on the Leader code' if b in der else 'own council class' if b in own else 'futures-led' if b in dom else 'order-flow/forecast' if b in gen else 't28/level-trail' if b in t28 else 'straddle/controls' if b in('straddle_spike','premium_momentum','random_entry') else 'pullback/range/breakout'
    summ=b in('conductor_alpha','conductor_s17','conductor_y23','trial_summit','trial_plan_pressure','trial_entry')
    r=dict(book=b,family=fam)
    r['quote_not_stale_at_signal']='source book' if a else 'yes (5 s)' if b in coun else 'yes (15 s)'
    r['first_price_after_signal']='source book' if a else 'yes (3 s, 10 s if engine slow)'
    r['price_between_20_and_600']='source book' if a else Y(b not in coun)
    r['spread_limit']=Y(b in('rev_fbreak','summit_turn'),'yes (2 %)')
    r['option_runup_limit']=Y(b in('t28_nohigh','t28_cheap'),'yes (under 98 % of 5-min high)')
    r['index_already_moved_limit']='yes (late Opening-range only)' if b=='conductor_pl' else 'yes (Breakout jump rule)' if summ and b!='conductor_alpha' else Y(b in dom,'yes (3 x normal 15-s move since the start)') if b in dom else 'yes (150 s after the spike)' if b=='straddle_spike' else 'yes (11 min, normal days)' if b=='c20_9s' else 'no'
    r['volatility_rise_limit']='yes (1.5 points)' if b in dom else 'yes (3.5 over day median; expiry jump)' if b in y else 'yes (expiry jump only)' if b in x else 'SKIPPED (parent has it)' if b in der else 'no'
    r['worth_the_time_decay']='yes' if b in gt|{'t28_req','t28_cheap','ch_break'} else 'part (after a loss)' if b in y|x|{'c20_8x'} else 'no'
    r['rebuy_only_cheaper']='yes' if b in t28 else 'FLAG SET, NEVER READ' if b in coun else 'no'
    r['price_against_fair_value']='yes (forecast on the ask)' if b in('p02_clock','p02_top1','p05_adaptive') else 'part (picks cheapest strike, expiry)' if b=='t28_cheapK' else 'yes (entry model)' if b in('conductor_y23','trial_entry') else 'no'
    r['price_moved_since_signal_limit']='no'; r['order_against_quantity_shown']='priced from 23 Dec, never refused' if a else 'no'; r['late_volatility_warning_refuses']='no (recorded only)'
    rows.append(r)
C=pd.DataFrame(rows)
T=F[F.period=='last30'].copy(); u=T.drop_duplicates('trade'); Q={'run60':('prem60',.8),'avg10':('vs_avg10',.8),'slip':('slip_pct',.8),'spread':('spread_pct',.8),'vol':('iv_chg5',.8)}
for k,(c,q) in Q.items(): T['d_'+k]=T[c]>=u[c].quantile(q)
g=T.groupby('book'); C=C.set_index('book').join(g.agg(trades30=('cost','size'),dear=('dear','sum'),dear_lost=('dear',lambda s:0),run60=('d_run60','sum'),slip=('d_slip','sum'),spread=('d_spread','sum'),vol=('d_vol','sum'))); C['dear_lost']=T[T.dear&(T.cost<=0)].groupby('book').size(); C.fillna({'dear_lost':0}).reset_index().to_csv('checks.csv',index=False); print(len(C))
T['fam']=T.book.map(C.family); T['runchk']=T.book.isin(['t28_nohigh','t28_cheap']); T['idxchk']=T.book.map(C.index_already_moved_limit).ne('no'); T['volchk']=T.book.map(C.volatility_rise_limit).str.startswith('yes'); T['spchk']=T.book.map(C.spread_limit).ne('no'); T['anychk']=T.runchk|T.volchk|T.idxchk|T.book.isin(t28)
N=T[~T.book.isin(acc)]
def ln(z): v=z.drop_duplicates('trade'); return f'rows {len(z)} distinct {len(v)} lost {(v.cost<=0).sum()} avg {v.cost.mean():+.2f}'
print('dear any, books',ln(N[N.dear]),'accounts',ln(T[T.book.isin(acc)&T.dear]))
for n,m,c in(('run60','d_run60','runchk'),('run60 vs index or option check','d_run60','idxchk'),('spread','d_spread','spchk'),('vol','d_vol','volchk'),('2of5','dear','anychk')):
    for f in(False,True): z=N[N[m]&(N[c]==f)]; print(n,'CHECK' if f else 'no check',ln(z))
z=N[N.dear&(N.quantile if False else True)]; print(N.groupby('fam').apply(lambda z:pd.Series(dict(books=z.book.nunique(),trades=len(z),dear=z.dear.sum(),share=round(z.dear.mean(),2),dear_avg=round(z[z.dear].cost.mean(),2),fair_avg=round(z[~z.dear].cost.mean(),2),lost_dear=int((z[z.dear].cost<=0).sum())))).to_string())
for b in('apex_edge','spot_orb45'): z=T[T.book==b]; print(b,len(z),'dear',z.dear.sum(),'dear lost',(z[z.dear].cost<=0).sum(),z[z.dear].cost.mean().round(2),'fair',z[~z.dear].cost.mean().round(2),'run60 dear',z.d_run60.sum())
A=F[F.book.isin(acc)&F.fill_entry.notna()].copy(); A['x']=(A.fill_entry/A.ask_rec-1)*100; A['z']=(A.fill_entry/A.entry2-1)*100
print('ACCT fills',A.groupby(['day','fill_in']).x.agg(['size','mean','max']).round(3).to_string()); print(A.drop_duplicates(['day','trade'])[['day','fill_in','x','size']].groupby('fill_in').agg(['size','mean','max']).round(2).to_string())
r=pd.concat([F[(F.period=='last30')&(F.late==True)]]).drop_duplicates('trade'); print('late looks',len(r),r.day.nunique(),'move>2',(r.move>2).sum(),'cost',r.cost.mean(),(r.cost<=0).sum(),r.fill_delay.max(), 'move>1',(r.move>1).sum(),r[r.move>1].cost.mean())
