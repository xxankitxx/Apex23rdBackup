"""Agent 26: own extract of the dated paper ledgers, straight from the JSON. usage a0_ledger.py FROM TO"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,glob,sys,time,pickle,gzip,gc
t0=time.time(); lo,hi=sys.argv[1:3]
KEEP='key rr strike expiry qty lots entry exit t_in t_out hold_s time_in time_out true_fill fill_entry fill_exit fill_in fill_out net_rs pnl_rs fees_rs buy_fee entry_bid entry_ask exit_bid exit_ask reason gap stale_exit sr_in sr_breaks lv_ahead spot_in fut_in iv_in delta_in peak_pts best_prem worst_pts src trigger_ltp capital_after exit_plan fill_in_why fill_out_why floor floor_px lock be_floor be_armed'.split()
out=[]
for p in sorted(glob.glob('D:/ApexOptions/data/paper/20??-??-??.json')):
    day=os.path.basename(p)[:10]
    if not lo<=day<=hi: continue
    s=open(p,encoding='utf-8').read(); d=json.loads(s); del s; n=0
    for bk,b in d.items():
        if not isinstance(b,dict) or not isinstance(b.get('trades'),list): continue
        for j,t in enumerate(b['trades'],1):
            r={k:t[k] for k in KEEP if k in t and t[k] is not None}; r.update(day=day,book=bk,row=j,cap0=b.get('capital')); out.append(r); n+=1
    del d; gc.collect(); print(day,n,round(time.time()-t0,1),flush=True)
pickle.dump(out,gzip.open(f'led_{lo}.pkl.gz','wb',compresslevel=3)); print(len(out),round(time.time()-t0,1))
