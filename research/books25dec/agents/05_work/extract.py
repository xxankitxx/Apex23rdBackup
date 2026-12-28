import json,glob,os,pandas as pd
rows=[]
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-??-??.json')):
    d=os.path.basename(p)[:10]
    for k,v in json.load(open(p,encoding='utf-8')).items():
        if not isinstance(v,dict): continue
        P=v.get('p') or {}
        fam='account' if P.get('conductor') else 'council' if P.get('council') else 'gen' if P.get('gen') else 'random' if 'random' in k else 'momentum' if 'momentum' in k else 'orb' if P.get('entry_mode')=='orb' else 'pullback' if P.get('entry_mode')=='pullback' else 'spot_break' if P.get('spot_dc') else 'spike' if P.get('spike') else 'episode'
        for t in v.get('trades') or []:
            fe=t.get('fill_ev') or {}; w=t.get('weather_trig') or {}
            f=w.get('f') if isinstance(w.get('f'),dict) else w
            def g(n):
                if n in w: return w[n]
                for x in w.values():
                    if isinstance(x,dict) and n in x: return x[n]
            rows.append(dict(day=d,book=k,fam=fam,mode=P.get('entry_mode'),key=t.get('key'),qty=t.get('qty'),entry=t.get('entry'),ebid=t.get('entry_bid'),eask=t.get('entry_ask'),t_in=t.get('t_in'),t_out=t.get('t_out'),trig_t=t.get('trigger_t'),trig_px=t.get('trigger_ltp'),delay=t.get('fill_delay_s'),slip=t.get('fill_slip'),late=t.get('late_entry'),late_gap=t.get('late_gap_s'),gap=fe.get('max_step_gap_s'),page=fe.get('print_age_s'),tage=t.get('trade_age_in'),tage_o=t.get('trade_age_out'),lapsed=g('req_lapsed_n'),retry=g('req_retry_n'),ex=t.get('exit'),xbid=t.get('exit_bid'),xask=t.get('exit_ask'),xt=t.get('exit_trigger_t'),xpx=t.get('exit_trigger_px'),xdelay=t.get('exit_fill_delay_s'),stale=t.get('stale_exit'),xage=t.get('exit_quote_age'),lvm=g('trig_ltp_vs_mid_pts'),tpage=g('trig_print_age_s'),p95=g('eng_p95_ms'),qok=g('trig_quote_ok'),reason=t.get('reason'),ret=t.get('ret_pct'),true=t.get('true_fill'),fin=t.get('fill_entry'),fout=t.get('fill_exit'),net=t.get('net_rs'),blackout_gap=t.get('gap')))
d=pd.DataFrame(rows); d.to_pickle('rows.pkl')
print(len(d),d.fam.value_counts().to_dict()); print(d[d.fam=='episode'].book.value_counts().head(20)); print(d.groupby('day').agg(n=('entry','size'),has=('delay','count'),med=('delay','median'),p90=('delay',lambda x:x.quantile(.9)),late=('late','sum'),tagemin=('tage','min'),lapsed=('lapsed','sum'),gap=('gap','median'),xmed=('xdelay','median'),x90=('xdelay',lambda x:x.quantile(.9)),stale=('stale','sum')).to_string())
