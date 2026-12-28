"""Step 5: a small extract of the all-books file: the two live books, and every sale by the same +18 % lock (all books).
Checked against the dated ledger of 24 Dec. Reads only; writes pair.csv and locks.csv here."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pandas as pd
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'
use='session book row src time_in time_out t_in t_out hold_s key expiry rr strike qty entry exit entry_bid entry_ask exit_bid exit_ask best_prem peak_pts exit_trigger_px exit_fill_delay_s gap stale_exit true_fill fill_entry fill_exit fees_rs net_rs pnl_rs ret_pct reason ep_type adjustment'.split()
d=pd.read_csv(R+'docs/194_ALL_RECORDED_TRADES_25DEC.csv',usecols=use,encoding='utf-8-sig',low_memory=False)
print(len(d),d.book.nunique(),'books')
pair=d[d.book.isin(['apex_edge','spot_orb45'])]; pair.to_csv(H+'pair.csv',index=False)
r=d.reason.fillna('')
lk=d[r.str.startswith('LOCK')]; lk.to_csv(H+'locks.csv',index=False)
fl=d[r.str.startswith('FLOOR')]; fl.to_csv(H+'floors.csv',index=False)
print('pair rows',pair.groupby('book').size().to_dict(),'lock sales',len(lk),'in',lk.book.nunique(),'books; pf floor sales',len(fl),fl.book.unique()[:5])
print(r.str.replace(r'[^A-Z_ ].*','',regex=True).str.strip().value_counts().head(45).to_string())
