import pandas as pd,numpy as np,json
T=pd.read_pickle('T2.pkl'); T=T[T.book!='random_entry'].copy(); LIM=json.load(open('lim.json'))
wrong={('2026-11-25','PE'),('2026-12-01','PE'),('2026-12-08','CE'),('2026-12-10','PE')}
T['dear_n']=sum((T[k]>=v).astype(int) for k,v in LIM.items()); NM=dict(prem60='rose fast in the last minute',vs_avg10='far above its 10-min average',slip_pct='paid above the signal price',spread_pct='wide gap',iv_rise='fear price jumped')
def checks(x):
    o=[NM[k] for k,v in LIM.items() if getattr(x,k)>=v]
    if x.book=='apex_edge' and x.z<-1.5: o.append('OLD ACCOUNT CHECK falling knife (z %.1f)'%x.z)
    if x.book!='apex_edge' and x.day_move>=.5: o.append('conductor_pl late rule (Nifty %.2f %% gone)'%x.day_move)
    if x.book=='spot_orb45' and (x.day,x.rr) in wrong: o.append('RIGHT OPENING RANGE (fix on from 28 Dec)')
    r=x.refused_by if isinstance(x.refused_by,str) else ''
    n={y.split(': ',1)[1].split('(')[0].strip()[:60] for y in r.split('; ') if ': ' in y}
    n={y for y in n if 'falling knife' not in y and 'session trades' not in y}
    return o+['refused live by an account: '+y for y in sorted(n)]
HOW=dict(WON='won',STRAIGHT='never 1 % up',SMALL_UP='1 to 5 % up first',UP_5='5 to 10 % up first',UP_10='10 % or more up first')
def why(x):
    n=f"Nifty went at best {x.nifty_high:.0f} points our way and {abs(x.nifty_low):.0f} against"; r=str(x.reason).upper(); h=f"{x.hold:.0f} min"
    if x.cost>0: return f"{n}; option best {x.best:+.0f} %; sold after {h} ({'target' if 'TARGET' in r else 'booked at a level' if 'BOOK' in r else 'profit lock' if 'LOCK' in r else 'time' if 'TIME' in r or 'FLAT' in r or 'CLOSE' in r else 'exit rule'})."
    e='the -10 % stop' if 'STOP' in r and ('PREM' in r or r=='STOP') else 'time ran out' if 'TIME' in r or 'FLAT' in r or 'CLOSE' in r else 'Nifty crossed the far side of the range' if 'OPP' in r or 'BACK THROUGH' in r else 'the profit lock' if 'LOCK' in r else 'its exit rule'
    if x.how=='STRAIGHT': s='Wrong side from the first moment'
    elif x.how=='SMALL_UP': s=f'Only a small lift (+{max(x.best,0):.0f} % after {x.t_best:.0f} min), then it turned'
    else: s=f'Was {x.best:+.0f} % after {x.t_best:.0f} min and gave it all back; nothing protects a gain that small' if x.book!='apex_edge' or x.best<20 else 'Gave back'
    d=' It stood at a loss mostly from time decay: Nifty barely moved.' if x.nifty_high<8 and abs(x.nifty_low)<12 else ''
    return f"{s}; {n}; {e} sold it after {h}.{d}"
T['checks']=['; '.join(checks(x)) for x in T.itertuples()]; T['lost_how']=T.how.map(HOW); T['sentence']=[why(x) for x in T.itertuples()]
C=dict(book='book',day='day',buy='buy_time',sell='sell_time',key='contract',exp='expiry_day',print_price='last_price_at_buy',paid='price_paid',over_print='paid_over_last_price_pct',prem60='rise_60s_pct',prem300='rise_5min_pct',vs_avg10='over_10min_avg_pct',pos10='place_in_10min_range',slip_pct='over_signal_price_pct',spread_pct='gap_pct',iv_rise='iv_rise',level_dear='dearer_than_last_time_nifty_was_here_pct',dear_n='dear_count_of_5',best='best_pct',t_best='minutes_to_best',worst='worst_pct',sold='sold_at',cost='result_pct',lost_how='how_it_went',nifty_high='nifty_best_pts',nifty_low='nifty_worst_pts',z='futures_push_z',after10='best_10min_after_sale_pct',reason='exit_reason',sentence='why',checks='checks_that_would_have_refused')
O=T[list(C)].rename(columns=C); n=O.select_dtypes('number').columns; O[n]=O[n].round(2); O['contract']=O.contract.str.replace('NIFTY|OPT|','',regex=False); O.sort_values(['day','buy_time','book']).to_csv('live_trades.csv',index=False); print(len(O),O.book.value_counts().to_dict())
T['dear']=T.dear_n>=2
def s(x): return f"{len(x)} tr, lost {(x.cost<=0).sum()}, straight {(x.how=='STRAIGHT').sum()}, avg {x.cost.mean():+.2f}, days {x.day.nunique()}"
for b in T.book.unique():
    x=T[T.book==b]; print('\n',b,s(x)); print({h:(int((x.how==h).sum()),round(x.cost[x.how==h].sum())) for h in ('STRAIGHT','SMALL_UP','UP_5','UP_10','WON')})
    for p in ('last30','early16'): y=x[x.period==p]; print(p,'DEAR',s(y[y.dear]),'| FAIR',s(y[~y.dear]))
    L=x[x.cost<=0]; print('losers with NO check at all',int((L.checks=='').sum()),'of',len(L),'| winners some check would refuse',int((x[x.cost>0].checks!='').sum()),'of',(x.cost>0).sum(),'| straight with no check',int((L[L.how=='STRAIGHT'].checks=='').sum()))
    print('paid - last price: mean',x.over_print.mean().round(2),'>=0.5:',(x.over_print>=.5).sum(),'<=-0.5:',(x.over_print<=-.5).sum(),'range',x.over_print.min().round(2),x.over_print.max().round(2))
    for k,v in LIM.items():
        m=x[k]>=v
        if m.any(): print('  ',NM[k],f'>={v}','flagged',s(x[m]),'| rest avg %+.2f'%x.cost[~m].mean())
    if b!='apex_edge': m=x.day_move>=.5; print('   late rule',s(x[m]),'| rest',s(x[~m]))
    m=x.level_dear>1; print('   dearer than last time at this level',s(x[m]) if m.any() else '-','known for',x.level_dear.notna().sum())
