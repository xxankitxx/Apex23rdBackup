"""One table of all 51,122 rows from docs/194's export, checked row by row against my own reads of the ledgers."""
import hdr, time, pickle, gzip, glob, numpy as np, pandas as pd
t0=time.time();c0=time.process_time()
use='session book row t_in t_out hold_s key strike rr expiry qty entry exit true_fill fill_entry fill_exit net_rs pnl_rs gap reason time_in time_out paid_per_unit sold_per_unit recorded_result_rs entry_bid entry_ask trigger_ltp ep_type src'.split()
T=pd.read_csv('D:/ApexOptions/docs/194_ALL_RECORDED_TRADES_25DEC.csv',usecols=use,encoding='utf-8-sig',dtype={'session':'category','book':'category','key':'category','rr':'category','expiry':'category','gap':str,'true_fill':str,'time_in':str,'time_out':str,'ep_type':'category','src':'category'})
T=T.rename(columns={'session':'day'}); print('rows',len(T),'days',T.day.nunique(),'books',T.book.nunique(),f'cpu {time.process_time()-c0:.0f}s',flush=True)
T.to_pickle('T.pkl.gz')
L=[]
for f in ('extract_0.pkl.gz','extract_1.pkl.gz','extract_d.pkl.gz'):
    try: cols,rows,_,_=pickle.load(gzip.open(f,'rb'))
    except FileNotFoundError: print('missing',f); continue
    L.append(pd.DataFrame(rows,columns=cols))
E=pd.concat(L,ignore_index=True)[['day','book','row','key','t_in','t_out','hold_s','qty','entry','exit','net_rs','pnl_rs','true_fill','fill_entry','fill_exit','gap','reason','entry_bid','entry_ask','trigger_ltp']]
T['day']=T.day.astype(str);T['book']=T.book.astype(str);T['key']=T.key.astype(str)
M=E.merge(T,on=['day','book','row'],how='outer',suffixes=('_e','_t'),indicator=True)
M=M[M.day.isin(E.day.unique())]
print('rows on the checked days: ledger',len(E),'merge',M._merge.value_counts().to_dict())
B=M[M._merge=='both']
for k in ('t_in','t_out','hold_s','qty','entry','exit','net_rs','pnl_rs','fill_entry','fill_exit','entry_bid','entry_ask','trigger_ltp'):
    a=pd.to_numeric(B[k+'_e'],errors='coerce');b=pd.to_numeric(B[k+'_t'],errors='coerce')
    bad=~((a-b).abs()<1e-3)&~(a.isna()&b.isna()); print(f'  {k:12} differ {int(bad.sum())} (blank in both {int((a.isna()&b.isna()).sum())})')
print('  key differ',int((B.key_e!=B.key_t).sum()),'reason differ',int((B.reason_e.fillna('')!=B.reason_t.fillna('')).sum()),'gap differ',int((B.gap_e.astype(str)!=B.gap_t.astype(str)).sum()),'true_fill differ',int(((B.true_fill_e==True)!=(B.true_fill_t=='True')).sum()))
# December days: the other project table, built from the ledgers by research/books25dec/facts.py
X=pd.read_csv('D:/ApexOptions/research/books25dec/trades.csv',usecols=['day','book','rr','strike','expiry','t_in','t_out','entry','exit','ret'],low_memory=False)
X['row']=X.groupby(['day','book']).cumcount()+1
print('books25dec/trades.csv rows',len(X),'days',X.day.nunique())
D=T.merge(X,on=['day','book','row'],how='outer',suffixes=('','_x'),indicator=True); print('match',D._merge.value_counts().to_dict())
Z=D[D._merge=='both']
for k in ('t_in','t_out','entry','exit','strike'):
    a,b=pd.to_numeric(Z[k],errors='coerce'),pd.to_numeric(Z[k+'_x'],errors='coerce'); bad=~((a-b).abs()<1e-3)&~(a.isna()&b.isna()); print('  second table',k,'differ',int(bad.sum()))
q=(Z.pnl_rs/(Z.exit-Z.entry)).where((Z.exit-Z.entry).abs()>0.5); print('  units check: pnl / price move against qty, rows',int(q.notna().sum()),'differ by more than 1 %',int(((q/Z.qty-1).abs()>.01).sum()))
print(f'cpu {time.process_time()-c0:.0f}s wall {time.time()-t0:.0f}s')
