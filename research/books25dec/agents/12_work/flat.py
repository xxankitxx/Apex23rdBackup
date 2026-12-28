"""All raw trade records of the taped days with the stop fields the shared csv leaves out -> rec.pkl"""
import json,glob,os,pandas as pd
F='key expiry dte_in entry entry_bid entry_ask t_in t_out exit exit_bid exit_ask ret_pct reason exit_trigger_px exit_trigger_t exit_fill_delay_s stale_exit exit_quote_age fill trigger_t fut_in fut_out spot_in stop_spot delta_in late_source_exit ep_type src worst_pts rr dir'.split()
R=[]
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-??-??.json')):
    d=os.path.basename(p)[:10]
    for b,v in json.load(open(p,encoding='utf-8')).items():
        if not isinstance(v,dict): continue
        for t in v.get('trades') or []:
            if not t.get('entry') or t.get('ret_pct') is None: continue
            x={k:t.get(k) for k in F}; x.update(day=d,book=b,pb_origin=(t.get('pb') or {}).get('origin') if isinstance(t.get('pb'),dict) else None,orb=bool(t.get('orb')),ev=str([k for k in t if 'stall' in k or 'step' in k])[:80]); R.append(x)
D=pd.DataFrame(R); D.to_pickle('rec.pkl'); print(len(D)); print(D.isna().mean().round(2).to_string()); print(D.ev.value_counts().head()); print(D.tail(2).T.to_string())
