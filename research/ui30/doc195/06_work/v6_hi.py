"""Second look: 195H (170 books) and 195I (46 days) against a recount with new code from all_small.pkl."""
import hdr, csv, numpy as np, pandas as pd
P='D:/ApexOptions/docs/'; D=pd.read_pickle('all_small.pkl')
for c in ('day','book','key','st'): D[c]=D[c].astype(str)
ok=D.ok.astype(bool); w=D.res>0; l=D.res<0; ng=l&(D.best_net<=0); up=D.hi.round(5)
F=pd.DataFrame(dict(book=D.book,day=D.day,n=1,positive=w,negative=l,observed=D.st=='seen',quality=ok,qual_win=ok&w,qual_loss=ok&l,no_green_loss=ok&ng,peak_ge5_loss=ok&l&(up>=5),peak_ge10_loss=ok&l&(up>=10)))
M=F.drop(columns='day').groupby('book').sum().astype(int)
H=pd.read_csv(P+'195H_BOOK_PATH_SUMMARY_25DEC.csv',encoding='utf-8-sig').set_index('book'); c=list(M.columns); d=(M.reindex(H.index)[c]!=H[c]); print('195H books',len(H),'same books',set(H.index)==set(M.index),'| numbers checked',d.size,'differ',int(d.values.sum()),'| columns in the file',len(H.columns),'has a name column',any('name' in x for x in H.columns))
print('sums',M.sum().to_dict())
sel={r['session']:r['book'] for r in csv.DictReader(open(P+'194_DAILY_EXPORT_INDEX_25DEC.csv',encoding='utf-8-sig'))}; sel.update({'2026-11-02':'c20_9x','2026-11-09':'conductor'})
I=pd.read_csv(P+'195I_DAY_RESULTS_25DEC.csv',encoding='utf-8-sig').set_index('date'); bad=0; R=[]
for d0 in I.index:
    m=(D.day==d0)&(D.book==sel[d0]); x=D[m].sort_values('t_in'); v=np.concatenate([[0],x.res.values.cumsum()]); pk=v.max()
    a=dict(result_rs=v[-1],closed_peak=pk,giveback_from_closed_peak=pk-v[-1],worst_closed_drawdown=(np.maximum.accumulate(v)-v).max(),gross_wins=x.res[x.res>0].sum(),loss_total=x.res[x.res<0].sum()); a.update({k:int(F.loc[m,k].sum()) for k in c})
    for k,u in a.items():
        if abs(u-float(I.at[d0,k]))>.011: bad+=1; print('differs',d0,k,I.at[d0,k],u)
    R.append((d0,pk,v[-1],pk-v[-1]))
print('195I days',len(I),'numbers checked',len(I)*len(a),'differ',bad)
R=pd.DataFrame(R,columns=['day','high','end','fall']); u=R[R.high>0]; print('above zero',len(u),'| ended lower',int((u.fall>.005).sum()),'| at or below zero',int((u.end<=0).sum()),'| in December',int(((u.end<=0)&(u.day>='2026-12')).sum())); print(u.sort_values('fall',ascending=False).head(7).round(2).to_string(index=False))
