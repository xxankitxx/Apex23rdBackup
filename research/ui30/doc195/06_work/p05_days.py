"""195I: every day from the raw table and my own paths; and which book each day's account export really is."""
import hdr, csv, glob, os, numpy as np, pandas as pd
D=pd.read_pickle('D.pkl.gz'); P='D:/ApexOptions/docs/'
sel={r['session']:r['book'] for r in csv.DictReader(open(P+'194_DAILY_EXPORT_INDEX_25DEC.csv',encoding='utf-8-sig'))}; sel.update({'2026-11-02':'c20_9x','2026-11-09':'conductor'})
I=pd.read_csv(P+'195I_DAY_RESULTS_25DEC.csv',encoding='utf-8-sig').set_index('date'); bad=0; rows=[]
print('days',len(I),'first book used per day',pd.Series(sel).value_counts().to_dict())
for d in I.index:
    x=D[(D.day==d)&(D.book==sel[d])].sort_values('row'); v=x.res.values; eq=np.concatenate(([0],np.cumsum(v))); hi=np.maximum.accumulate(eq)
    w,l,o=x.res>0,x.res<0,x.ok; need=np.maximum(0,-x.res/x.qty); y=x.ask60.notna()
    m=dict(recorded=x.recorded_result_rs.sum(),gross_wins=v[v>0].sum(),loss_total=v[v<0].sum(),result_rs=v.sum(),closed_peak=eq.max(),giveback_from_closed_peak=eq.max()-eq[-1],worst_closed_drawdown=(hi-eq).max(),n=len(x),positive=w.sum(),negative=l.sum(),observed=(x.st=='seen').sum(),quality=o.sum(),qual_win=(o&w).sum(),qual_loss=(o&l).sum(),
      first_red=(o&(x.first_net<0)).sum(),red_win=(o&w&(x.first_net<0)).sum(),no_green_loss=(o&l&(x.best_net<=0)).sum(),peak_ge5_loss=(o&l&(x.hi.round(5)>=5)).sum(),peak_ge10_loss=(o&l&(x.hi.round(5)>=10)).sum(),winner_below5=(o&w&(x.lo.round(5)<=-5)).sum(),any_size=(o&(x.nfull>0)).sum(),size_any_green_loss=(o&l&(x.best_net_full>0)).sum(),
      loss_sized_ask=(o&l&y).sum(),loss_sized_cheaper=(o&l&y&(x.ask60<x.paid_per_unit-.001)).sum(),loss_sized_offset=(o&l&y&((x.paid_per_unit-x.ask60)>=need-1e-5)).sum(),win_sized_ask=(o&w&y).sum(),win_sized_cheaper=(o&w&y&(x.ask60<x.paid_per_unit-.001)).sum())
    for k,a in m.items():
        if abs(float(a)-float(I.at[d,k]))>.011: bad+=1; print('  differs',d,k,'theirs',I.at[d,k],'mine',round(float(a),2))
    rows.append(dict(day=d,**m))
R=pd.DataFrame(rows); n=len(I)*(len(I.columns)-2); print('cells compared',n,'differ',bad)
up=R.closed_peak>0; print('days above zero at some point',int(up.sum()),'| ended below their high',int((up&(R.giveback_from_closed_peak>.005)).sum()),'| finished at or below zero',int((up&(R.result_rs<=0)).sum()),'| of these in December',int((up&(R.result_rs<=0)&(R.day>='2026-12')).sum()),'of',int((R.day>='2026-12').sum()))
print('positive days',int((R.result_rs>0).sum()),'sum',round(R.result_rs.sum(),2)); print(R.sort_values('giveback_from_closed_peak',ascending=False)[['day','closed_peak','result_rs','giveback_from_closed_peak']].query('closed_peak>0').head(6).round(2).to_string(index=False))
# which books carry the same trades as the day's own export file
for f in sorted(glob.glob('D:/ApexOptions/data/paper/trades_20??-??-??.csv')):
    d=os.path.basename(f)[7:17]; raw=open(f,encoding='utf-8-sig',errors='replace').read(); r=list(csv.DictReader(raw.splitlines())); 
    if d in('2026-10-19','2026-11-23','2026-12-24'): print(d,'export columns',list(r[0])[:40] if r else raw[:100])
    if not r or 'time_in' not in r[0]: print('  ',d,'export rows',len(r)); continue
    a=[(q['time_in'],q.get('rr'),float(q['strike']),round(float(q['entry']),2),round(float(q['exit']),2)) for q in r]; g=D[D.day==d]; hit=[]
    for b,x in g.groupby('book'):
        if [(t.time_in,t.rr,float(t.strike),round(t.entry,2),round(t.exit,2)) for t in x.sort_values('row').itertuples()]==a: hit.append(b)
    if sel.get(d) not in hit: print('  ',d,'chosen',sel.get(d),'export rows',len(r),'books that match it exactly',hit[:8])
print('export check done')
