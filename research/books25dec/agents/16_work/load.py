import json,glob,os,re,pickle
FAM=re.compile(r'^(t28_|spot_pb45|spot_dual|lvl_trail|edge_|apex_edge|premium_momentum|straddle_spike|spot_ft_prem10|futures_only|m\d|gap\d|random_entry|spot_dc12_t12)')
out=[];keys=set()
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-??-??.json')):
    d=os.path.basename(p)[:10]
    for k,v in json.load(open(p,encoding='utf-8')).items():
        if not isinstance(v,dict) or not FAM.match(k): continue
        for t in v.get('trades') or []:
            keys|=set(t)
            r={x:t.get(x) for x in 'rr strike expiry t_in t_out entry exit ret_pct reason ep_type why pb signal signal_trig trigger_t trigger_ltp fill_delay_s fill trig_str trig_unit gt_ratio edge_in edge_trig delta_in iv_in spot_in fut_in fut_in_ltp lv_ahead regime episode best_spot stop_spot target_spot late_entry entry_ask entry_bid'.split()}
            r.update(day=d,book=k); out.append(r)
        if d=='2026-12-24' and k in('t28_fill','premium_momentum'):
            print(k,{a:(str(b)[:300]) for a,b in v.items() if a!='trades'})
pickle.dump(out,open('D:/ApexOptions/research/books25dec/agents/16_work/tr.pkl','wb'))
print(len(out)); print(sorted(keys))
