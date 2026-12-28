import json,glob,os,pickle,re
P='D:/ApexOptions/data/paper/'; out=[]
pat=re.compile(r'^(n0[126]_|p02_|p05_|s01_|s03_|fade_switch$|thr_|ch_break|sq_expand|adv_expand|itm_vw|mem_brk|pm_|rx_|fr_|fx_|c20_9y$|random_entry$)')
KW=['hw_fresh_w','hwf_fresh_w','depth_age_fut','range15','breadth60_dir','breadth_net','wmove60','mv60','mv300','mv5','bn300','squeeze','fut_age','spot_age','gaps_today','eng_max_ms','rx_edge']
KT=['strike','rr','expiry','entry','entry_bid','entry_ask','t_in','t_out','time_in','time_out','fut_in','fut_out','spot_in','delta_in','why','gx','ep_type','episode','reason','trigger_t','trigger_ltp','fill_delay_s','fill_ev','exit','exit_bid','exit_ask','ret_pct','hold_s','peak_bid','exit_trigger_t','fc_defer','re_leg','fc_sig','gap','dte_in','iv_in','late_entry','stale_exit','exit_fill_delay_s','peak_pts','worst_pts','st','fc']
for f in sorted(glob.glob(P+'2026-1[012]-??.json')):
    d=json.load(open(f,encoding='utf-8')); day=os.path.basename(f)[:10]; bs=d.get('books',d)
    n=0
    for b,x in bs.items():
        if not pat.match(b) or not isinstance(x,dict): continue
        for t in x.get('trades',[]):
            r={k:t.get(k) for k in KT}; r['day']=day; r['book']=b
            w=t.get('weather_trig') or {}; r.update({'w_'+k:w.get(k) for k in KW})
            s=t.get('signal_trig') or {}; r['r15_trig']=s.get('r15'); r['fut_trig_mid']=s.get('fut_mid'); r['range5_trig']=s.get('range5')
            r['nw']=len(w); out.append(r); n+=1
    print(day,n,flush=True); del d,bs
pickle.dump(out,open('D:/ApexOptions/research/books25dec/agents/17_work/raw.pkl','wb'))
