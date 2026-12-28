# last price, best bid and units for the eight held trades, second by second, small table for the page test
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json, math, numpy as np, pandas as pd
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/05_work/'
o=pd.read_pickle(W+'pairjson.pkl.gz'); e=o[o.acct&(o.session>='2026-12-23')]; out=[]
for r in e.itertuples():
    z=np.load(R+f'research/books25dec/px/{r.session}.npz'); k=[str(x) for x in z['keys']].index(r.key); v=np.round(z['a'][k].astype(float),2); age=z['age'][k]; b=int(z['base'])
    i,j=int(r.t_in)-b,int(r.t_out)-b
    out.append(dict(day=r.session,src=r.src,key=r.key,strike=int(r.strike),rr=r.rr,qty=int(r.qty),t_in=r.t_in,t_out=r.t_out,time_in=r.time_in,time_out=r.time_out,entry=r.entry,fill_entry=r.fill_entry,fill_exit=r.fill_exit,fill_in=r.fill_in,buy_fee=r.buy_fee,fees_rs=r.fees_rs,net_rs=r.net_rs,pnl_rs=r.pnl_rs,
        px=[[b+s+1,*[float(x) for x in v[s]],int(age[s]==0)] for s in range(i,j+1)]))
json.dump(out,open(W+'eight.json','w')); print(len(out),[len(x['px']) for x in out])
