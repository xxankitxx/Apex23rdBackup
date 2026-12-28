"""Every closed row of every book straight from data/paper/<day>.json, small columns only. Read only on data/."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys,glob,csv,time
W='research/ui30/doc195/02_work/'
C=('key t_in t_out hold_s qty entry entry_bid entry_ask exit exit_bid exit_ask trigger_t trigger_ltp trigger_bid trigger_ask fill_delay_s fill_slip '
   'trade_age_in trade_age_out exit_quote_age true_fill fill_entry fill_exit fill_in fill_out net_rs fees_rs pnl_rs ret_pct gap late_entry stale_exit '
   'exit_fill_delay_s exit_trigger_t exit_trigger_px reason src time_in time_out peak_bid mid_in').split()
def hook(d):
    if 't_in' in d and 'key' in d: 
        r={c:d.get(c) for c in C}; r['has_sr']=int(bool(d.get('sr_in'))); r['is_closed']=int('exit' in d); return r
    if 'trades' in d: return {'trades':d['trades']}
    if any(isinstance(v,dict) and 'trades' in v for v in d.values()): return d
    return None
lo,hi=sys.argv[1:3]; t0=time.time()
files=[f for f in sorted(glob.glob('data/paper/20??-??-??.json')) if lo<=os.path.basename(f)[:10]<=hi]
with open(W+f'ledger_{lo}.csv','w',newline='',encoding='utf-8') as g:
    w=csv.writer(g); w.writerow(['day','book','row']+C+['has_sr','is_closed'])
    for f in files:
        d=os.path.basename(f)[:10]; J=json.load(open(f,encoding='utf-8'),object_hook=hook); n=0
        for k,b in (J or {}).items():
            if not isinstance(b,dict): continue
            for i,t in enumerate(b.get('trades') or [],1):
                w.writerow([d,k,i]+[t[c] if t[c] is not None else '' for c in C]+[t['has_sr'],t['is_closed']]); n+=1
        print(d,len(J or {}),n,round(time.time()-t0,1),flush=True)
