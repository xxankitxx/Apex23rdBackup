"""Step 1: my own list of the account's trades, one row each, from the dated ledgers.
For every day with an exported trades_<day>.csv: which book of <day>.json has exactly those trades.
2 Nov and 9 Nov have no export: taken as the account named in apex/config.py for that day (c20_9x, conductor).
Reads only. Writes acct.json in this folder."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,json,glob,sys,time
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'
KEEP=('key','rr','strike','expiry','t_in','t_out','time_in','time_out','hold_s','qty','lots','entry','exit','reason','src','gap',
      'pnl_rs','ret_pct','best_prem','peak_pts','worst_pts','earned_floor_pct','earned_floor_kind','earned_floor_peak','lock_floor','lock_armed','lock_armed_at','lock_armed_px',
      'true_fill','fill_entry','fill_exit','fill_in','fill_out','fees_rs','net_rs','buy_fee','stale_exit','exit_trigger_px','exit_fill_delay_s',
      'entry_bid','entry_ask','exit_bid','exit_ask','trigger_ltp','adjustment','expiry','capital_after','gt_peak','peak_bid','council','ep_type')
def num(x):
    try: return float(x)
    except Exception: return None
def sig_json(t): return (t.get('time_in'),t.get('time_out'),t.get('rr'),round(float(t['strike'])),round(float(t['entry']),2),round(float(t['exit']),2),int(t['qty']))
def sig_csv(r): return (r['time_in'],r['time_out'],r['rr'],round(float(r['strike'])),round(float(r['entry']),2),round(float(r['exit']),2),int(float(r['qty'])))
out=H+'acct.json'; acc=json.load(open(out)) if os.path.exists(out) else {}
t0=time.time()
for p in sorted(glob.glob(R+'data/paper/20??-??-??.json')):
    day=os.path.basename(p)[:10]
    if day in acc: continue
    if time.time()-t0>50: print('stopped at',day,'- run again'); break
    c=R+f'data/paper/trades_{day}.csv'
    js=json.loads(open(p,'rb').read())
    books={k:b['trades'] for k,b in js.items() if isinstance(b,dict) and isinstance(b.get('trades'),list)}
    n_all=sum(len(v) for v in books.values())
    if os.path.exists(c):
        want=[sig_csv(r) for r in csv.DictReader(open(c,encoding='utf-8-sig'))]
        hit=[k for k,v in books.items() if len(v)==len(want) and [sig_json(t) for t in v]==want] if want else []
        src='export'
    else:
        want=None; name={'2026-11-02':'c20_9x','2026-11-09':'conductor'}.get(day); hit=[name] if name in books else []; src='named in config'
    pick='conductor' if 'conductor' in hit else (hit[0] if hit else None)
    acc[day]=dict(source=src,n_export=None if want is None else len(want),matches=hit,pick=pick,n_books=len(books),n_all=n_all,
                  trades=[{k:t.get(k) for k in KEEP if k in t} for t in books.get(pick,[])] if pick else [])
    print(day,src,'export rows',acc[day]['n_export'],'pick',pick,'of',len(hit),'n',len(acc[day]['trades']),'all',n_all,flush=True)
    del js,books
json.dump(acc,open(out,'w'))
print('days',len(acc),'with trades',sum(bool(v['trades']) for v in acc.values()),'trades',sum(len(v['trades']) for v in acc.values()),'all closes',sum(v['n_all'] for v in acc.values()),round(time.time()-t0,1),'s')
