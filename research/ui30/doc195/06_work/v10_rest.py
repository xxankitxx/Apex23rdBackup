"""Second look: every column of 195H (170 books x 20) and 195I (46 days x 27), new code, from D.pkl.gz."""
import hdr, csv, numpy as np, pandas as pd
P='D:/ApexOptions/docs/'; D=pd.read_pickle('D.pkl.gz')[['day','book','t_in','qty','res','recorded_result_rs','paid_per_unit','ok','st','first_net','best_net','hi','lo','nfull','best_net_full','ask60']]
D['day']=D.day.astype(str); D['book']=D.book.astype(str); ok=D.ok.astype(bool); w=D.res>0; l=D.res<0; y=D.ask60.notna(); off=D.paid_per_unit-D.ask60; need=(-D.res/D.qty).clip(lower=0).round(5)
C=dict(n=w|True,positive=w,negative=l,observed=D.st=='seen',quality=ok,qual_win=ok&w,qual_loss=ok&l,first_red=ok&(D.first_net<0),red_win=ok&w&(D.first_net<0),no_green_loss=ok&l&(D.best_net<=0),peak_ge5_loss=ok&l&(D.hi.round(5)>=5),peak_ge10_loss=ok&l&(D.hi.round(5)>=10),
 winner_below5=ok&w&(D.lo.round(5)<=-5),any_size=ok&(D.nfull>0),size_any_green_loss=ok&l&(D.best_net_full>0),loss_sized_ask=ok&l&y,loss_sized_cheaper=ok&l&y&(off>.001),loss_sized_offset=ok&l&y&(off.round(5)>=need),win_sized_ask=ok&w&y,win_sized_cheaper=ok&w&y&(off>.001))
F=pd.DataFrame(C).astype(int); F['book']=D.book; F['day']=D.day; k=list(C)
H=pd.read_csv(P+'195H_BOOK_PATH_SUMMARY_25DEC.csv',encoding='utf-8-sig').set_index('book'); M=F.groupby('book')[k].sum().reindex(H.index); assert set(k)==set(H.columns),set(H.columns)^set(k); d=(M!=H[k]); print('195H numbers',d.size,'differ',int(d.values.sum()))
for i,j in zip(*np.where(d.values)): print('   ',H.index[i],k[j],'theirs',H[k].iat[i,j],'mine',M.iat[i,j])
sel={r['session']:r['book'] for r in csv.DictReader(open(P+'194_DAILY_EXPORT_INDEX_25DEC.csv',encoding='utf-8-sig'))}; sel.update({'2026-11-02':'c20_9x','2026-11-09':'conductor'})
I=pd.read_csv(P+'195I_DAY_RESULTS_25DEC.csv',encoding='utf-8-sig').set_index('date'); n=bad=0
for e in I.index:
    m=(D.day==e)&(D.book==sel[e]); x=D[m].sort_values('t_in'); v=np.concatenate([[0],x.res.values.cumsum()]); a=dict(recorded=x.recorded_result_rs.sum(),gross_wins=x.res[x.res>0].sum(),loss_total=x.res[x.res<0].sum(),result_rs=v[-1],closed_peak=v.max(),giveback_from_closed_peak=v.max()-v[-1],worst_closed_drawdown=(np.maximum.accumulate(v)-v).max(),**F.loc[m,k].sum().to_dict())
    assert set(a)|{'basis','source'}==set(I.columns)
    for c,u in a.items():
        n+=1
        if abs(float(u)-float(I.at[e,c]))>.011: bad+=1; print('   ',e,c,'theirs',I.at[e,c],'mine',u)
print('195I numbers',n,'differ',bad)
