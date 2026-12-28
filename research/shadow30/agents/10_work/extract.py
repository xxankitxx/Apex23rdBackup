import json,sys,gc; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench as B, pandas as pd
bk="m1.5_s0.4 m1.5_s0.5 m1.5_s0.6 m2.0_s0.4 m2.0_s0.5 m2.0_s0.6 m2.5_s0.4 m2.5_s0.5 m2.5_s0.6 gap3_s0.4 gap5_s0.4 m2.0_s0.5_bookexit m2.0_s0.5_ivinterp m2.0_s0.5_novol m2.0_s0.5_trend m2.0_s0.5_d20 m2.0_s0.5_tvfast m1.5_s0.4_r002 gap3_s0.4_r002 m1.5_s0.4_r003 gap3_s0.4_r003 futures_only random_entry".split()
W=['gap_pts','mins_open','breadth_dir','er30','fmv60','fmv300','basket_gap','dom_z','ep_age_s','ep_n_cross','ep_max_s','sync_dir','imp_with','prem_chg1_pct','spread_pct','hw_vol_surge','fut_vol_surge','vwap_side_with','regime_with','rv5','phase_bucket']
R=[]
for d in B.days():
    J=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf-8'))
    for b in bk:
        for t in ((J.get(b) or {}).get('trades') or []):
            r=dict(day=d,book=b,**{k:t.get(k) for k in ('key','dir','t_in','t_out','trigger_t','episode','ep_type','fut_in','delta_in','dte_in','reason','regime','gap','why','stale_exit','iv_rise_in')})
            for nm,s in (('T',t.get('signal_trig') or {}),('I',t.get('signal') or {})):
                for k,v in s.items(): r[f'{nm}_{k}']=v
            w=t.get('weather_trig') or {}
            for k in W: r['w_'+k]=w.get(k)
            R.append(r)
    del J; gc.collect()
D=pd.DataFrame(R); D.to_pickle('D:/ApexOptions/research/shadow30/agents/10_work/raw.pkl')
print(D.shape); print(D.groupby('book').agg(n=('day','size'),days=('day','nunique'),sig=('T_S','count'),tr=('T_trend30','count'),Itr=('I_trend30','count')))
print(D[D.book=='futures_only'].iloc[-1].to_string())
