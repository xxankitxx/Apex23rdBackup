"""Every trade of apex_edge, spot_orb45 and the account's book of the day, straight from the engine's day files, with the levels and the
entry-time distances the engine wrote at the purchase. No result is printed here."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,re,glob,time,pickle,sys
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/20_work/'
acc={}
import csv
for r in csv.DictReader(open(R+'docs/194_DAILY_EXPORT_INDEX_25DEC.csv',encoding='utf-8-sig')): acc[r['session']]=r['book']
acc.update({'2026-11-02':'c20_9x','2026-11-09':'conductor'})           # confirmed by agent 01 from the engine's own log
F='key expiry strike rr qty lots time_in time_out t_in t_out trigger_t trigger_ltp entry exit entry_bid entry_ask exit_bid exit_ask true_fill fill_entry fill_exit fill_in fill_out buy_fee fees_rs net_rs pnl_rs hold_s gap reason adjustment dir spot_in fut_in delta_in iv_in dte_in ep_type best_prem peak_pts src sr_in sr_breaks lv_ahead orb pb target_spot stop_spot'.split()
WT='wall_up wall_dn wall_room gex_wall_ahead dist_hi dist_lo to_pdh to_pdl to_pdc sigma15 swing_ahead strike50_ahead sl_room_up_pct sl_room_dn_pct sl_n_res sl_n_sup sl_next_res hi_age_min lo_age_min premium spread_pct delta'.split()
dec=json.JSONDecoder(); out=[]; T=time.time()
for p in sorted(glob.glob(R+'data/paper/2026-??-??.json')):
    day=os.path.basename(p)[:10]; s=open(p,encoding='utf-8').read()
    for b in dict.fromkeys(['apex_edge','spot_orb45']+([acc[day]] if day in acc else [])):
        got=None
        for m in re.finditer(r'"%s"\s*:\s*\{'%re.escape(b),s):
            o,_=dec.raw_decode(s,m.end()-1)
            if isinstance(o,dict) and 'trades' in o: got=o; break
        if got is None: continue
        for i,t in enumerate(got['trades'],1):
            w=t.get('weather_trig') or {}; e=t.get('edge_in') or {}; sg=t.get('signal') or {}
            out.append(dict(day=day,book=b,row=i,acct=acc.get(day)==b,**{k:t.get(k) for k in F},**{'w_'+k:w.get(k) for k in WT},e_wall_up=e.get('wall_up'),e_wall_dn=e.get('wall_dn'),s_sigma15=sg.get('sigma15')))
    del s
pickle.dump(out,open(W+'trades.pkl','wb')); print(len(out),'rows',round(time.time()-T,1),'s')
from collections import Counter
print(Counter(r['book'] for r in out),'account rows',sum(r['acct'] for r in out))
for b in ('apex_edge','spot_orb45','ACCOUNT'):
    X=[r for r in out if (r['acct'] if b=='ACCOUNT' else r['book']==b)]
    print(b,len(X),'days',len({r['day'] for r in X}),'levels',sum(bool(r['sr_in']) for r in X),'weather',sum(r['w_dist_hi'] is not None for r in X),'wall fields',sum(r['e_wall_up'] is not None or r['e_wall_dn'] is not None for r in X),'spot_in',sum(r['spot_in'] is not None for r in X),'ask/bid',sum(r['entry_ask'] is not None and r['exit_bid'] is not None for r in X),'t_out',sum(r['t_out'] is not None for r in X),'adj',sum(bool(r['adjustment']) for r in X))
