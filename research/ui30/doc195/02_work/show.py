import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,sys
W='research/ui30/doc195/02_work/'; S=pd.read_pickle(W+'acct2.pkl'); wi=np.load(W+'windows.npz')['win_in']
for q in map(int,sys.argv[1:]):
    r=S.loc[q]; print(q,r.day,r.time_in,r.key,'part of second',round(r.t_in%1,3),'entry',r.entry,'bid/ask at fill',r.entry_bid,r.entry_ask,'fill',r.fill_entry,'trigger',r.trigger_ltp,'wait',r.fill_delay_s)
    w=wi[q]
    print('   ', '  '.join(f'{s:+d}: {w[10+s,0]:.2f} [{w[10+s,1]:.2f}/{w[10+s,2]:.2f}] a{w[10+s,3]:.0f}' for s in range(-4,5)))
