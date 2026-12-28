"""Compact the extracts; rebuild the strict screen (line 51) for the 334 account trades with my own numbers; compare with 195G."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,numpy as np,pandas as pd
W='research/ui30/doc195/02_work/'
if glob.glob(W+'ledger_2026*.csv'):
    L=pd.concat([pd.read_csv(f,low_memory=False) for f in sorted(glob.glob(W+'ledger_2026*.csv'))],ignore_index=True)
    P=pd.read_pickle(W+'paths.pkl'); assert (L.day==P.day).all() and (L.book==P.book).all() and (L.row==P.row).all()
    for c in P.columns:
        if c not in L.columns: L[c]=P[c]
    L.to_pickle(W+'all.pkl.gz'); print('compacted',L.shape)
    for f in glob.glob(W+'ledger_2026*.csv')+[W+'paths.pkl']: os.remove(f)
L=pd.read_pickle(W+'all.pkl.gz')
E=pd.read_csv('docs/194_DAILY_EXPORT_INDEX_25DEC.csv',usecols=['session','book','row'])
bk=E.drop_duplicates('session').set_index('session').book.to_dict(); print('exports',len(E),'days',len(bk))
bk.update({'2026-11-02':'c20_9x','2026-11-09':'conductor'})
S=L[[bk.get(d)==b for d,b in zip(L.day,L.book)]].copy(); print('selected rows',len(S),'days',S.day.nunique())
S['gapb']=S.gap.astype(str)=='True'
S['f_price']=~(S.near.abs()<=1); S['f_share']=~(S.share>=.8); S['f_gap']=~(S.gap_long<=10); S['f_late']=~(S.first_s<=5); S['f_ledger']=S.gapb
S['bad']=S[['f_price','f_share','f_gap','f_late','f_ledger']].any(axis=1)
print('pass',int((~S.bad).sum()),'flagged',int(S.bad.sum())); print({c:int(S[c].sum()) for c in S if c.startswith('f_')})
print('only price:',int((S.f_price&~S.f_share&~S.f_gap&~S.f_late&~S.f_ledger).sum()))
G=pd.read_csv('docs/195G_ACCOUNT_FILLS_25DEC.csv',usecols=['session','book','row','reliable_subset','quality_flags','near_record_pct','observed_share','longest_gap','first_s','first_bid','outcome_rs','status'])
M=S.merge(G,left_on=['day','book','row'],right_on=['session','book','row'],how='outer',indicator=True,suffixes=('','_g'))
print(M._merge.value_counts().to_dict())
print('my screen equals 195G on',int(((~M.bad).astype(int)==M.reliable_subset).sum()),'of',len(M))
for a,b in (('near','near_record_pct'),('share','observed_share'),('gap_long','longest_gap'),('first_s','first_s_g'),('first_bid','first_bid_g')):
    d=(M[a]-M[b]).abs(); print(a,'max difference',round(float(d.max()),6),'n compared',int(d.notna().sum()))
print(M.quality_flags.fillna('').value_counts().to_string())
S['outcome_rs']=M.set_index(['day','book','row']).outcome_rs.reindex(pd.MultiIndex.from_frame(S[['day','book','row']])).values
S.to_pickle(W+'acct.pkl')
x=S[(S.day=='2026-12-23')]; print(x[['time_in','key','entry','fill_entry','entry_bid','entry_ask','last_i','bid_i','ask_i','near','net_rs']].to_string())
x=S[(S.day=='2026-10-19')]; print(x[['time_in','key','entry','entry_bid','entry_ask','last_i','bid_i','ask_i','near','trade_age_in']].to_string())
print('selected without a stored sale time',int(S.t_out.isna().sum()))
