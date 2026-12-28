import json,gc,os,sys,pandas as pd
sys.path[:0]=['D:/ApexOptions/research/books25dec']; import bench as B
BK=['t28_d46','t28_gap','t28_dur20','t28_core','t28_all','t28_nohigh','t28_req','t28_cheap','t28_cheapK','t28_ts','lvl_trail_re','lvl_trail','t28_fill','t28_core_fill','t28_d46_fill','t28_ivfall','t28_bidpile','t28_gap_ts']
F=['strike','rr','expiry','t_in','time_in','t_out','time_out','trigger_t','spot_in','delta_in','iv_in','ep_type','why','trig_str','entry','entry_bid','entry_ask','exit','reason','band_fallback','dte_in','lv_ahead','regime','ret_pct','fill','pb','_reentry_otm']
out=[]
for d in B.days():
    p=f'D:/ApexOptions/data/paper/{d}.json'
    if not os.path.exists(p): print('no file',d); continue
    j=json.load(open(p,encoding='utf8'))
    for b in BK:
        if b not in j: continue
        for t in j[b].get('trades') or []:
            r={k:t.get(k) for k in F}; r['pb']=json.dumps(t.get('pb')); r['lv_ahead']=json.dumps(t.get('lv_ahead')); r['fill']=bool(t.get('fill')); r.update(day=d,book=b); out.append(r)
    del j; gc.collect()
x=pd.DataFrame(out); x.to_csv('raw.csv',index=False); print(len(x)); print(x.groupby(['book','ep_type','fill']).size().unstack(0).T.to_string())
