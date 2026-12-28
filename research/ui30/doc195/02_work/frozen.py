import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pandas as pd,numpy as np
L=pd.read_pickle('all.pkl.gz'); q=L[L.trade_age_in.astype(float)>3600].copy(); A=pd.read_pickle('acct2.pkl'); q['in_account']=q.index.isin(A.index).astype(int)
q['days_old']=(q.trade_age_in.astype(float)/86400).round(2); q[['day','book','row','time_in','key','entry','last_i','days_old','pnl_rs','in_account']].rename(columns={'last_i':'real_price_on_tape'}).to_csv('frozen_19oct.csv',index=False); print(len(q),q.days_old.unique(),q.in_account.sum())
