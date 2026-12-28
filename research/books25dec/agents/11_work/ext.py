import json,glob,os,pickle
F='key strike rr expiry entry entry_bid entry_ask exit exit_bid exit_ask exit_quote_age t_in t_out dir reason ret_pct why ep_type src exit_trigger_t exit_trigger_px exit_fill_delay_s stale_exit late_source_exit peak_bid pb_i earned_floor_val earned_floor_kind earned_floor_pct earned_floor_peak gt_peak gt_peak_t lock_armed lock_armed_at lock_armed_px lock_floor best_prem peak_pts peak_t worst_pts pb orb lv_ahead best_spot spot_in target_spot fut_in fut_out gx fill gap st true_fill fill_entry fill_exit net_rs exit_plan qty fc_defer hold_i best trail re_leg stop_fut trigger_t delta_in summit_take'.split()
R=[]
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-??-??.json')):
    d=os.path.basename(p)[:10]
    for k,v in json.load(open(p,encoding='utf-8')).items():
        if not isinstance(v,dict): continue
        for t in v.get('trades') or []:
            r={f:t.get(f) for f in F}; r['day']=d; r['book']=k; R.append(r)
import pandas as pd
x=pd.DataFrame(R); x.to_pickle('D:/ApexOptions/research/books25dec/agents/11_work/raw.pkl'); print(len(x)); print(x.notna().sum().to_string())
