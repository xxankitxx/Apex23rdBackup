import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pandas as pd, time
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/05_work/'
t=time.time()
use='session book row src time_in time_out t_in t_out trigger_t key expiry strike rr qty lots trigger_ltp fill_slip entry_bid entry_ask entry exit exit_bid exit_ask true_fill fill_entry fill_exit fill_in fill_out buy_fee fees_rs net_rs pnl_rs ret_pct hold_s gap reason paid_per_unit sold_per_unit'.split()
d=pd.read_csv(R+'docs/194_ALL_RECORDED_TRADES_25DEC.csv',usecols=use,encoding='utf-8-sig',low_memory=False)
ix=pd.read_csv(R+'docs/194_DAILY_EXPORT_INDEX_25DEC.csv',encoding='utf-8-sig')
print(ix.columns.tolist()); print(len(d),d.session.nunique(),d.book.nunique())
acc=dict(zip(ix.session,ix.book)); acc.update({'2026-11-02':'c20_9x','2026-11-09':'conductor'})
d['acct']=[acc.get(s)==b for s,b in zip(d.session,d.book)]
print('account rows',d.acct.sum(),'days',d[d.acct].session.nunique())
for b in ('apex_edge','spot_orb45','random_entry','conductor'): 
    x=d[d.book==b]; print(b,len(x),x.session.min(),x.session.max(),x.session.nunique())
d.to_pickle(W+'ledger.pkl')
print(d[d.acct].groupby('session').book.first().value_counts().to_dict())
print(round(time.time()-t,1),'s')
