import json,glob,os,pickle,re,sys
P='D:/ApexOptions/data/paper/'; F=('key','t_in','t_out','time_in','time_out','entry','exit','trigger_t','reason','why','lots','qty','capital_after','src','rule','tier','fill_entry','fill_exit','fill_in','fill_out','fees_rs','net_rs','buy_fee','true_fill','pnl_rs','ret_pct','fill_delay_s','exit_fill_delay_s','stale_exit','late_source_exit','adjustment','late_entry','takeover','entry_bid','entry_ask','exit_bid','exit_ask','best_prem','spot_in','exit_trigger_t','exit_trigger_px','trigger_ltp','exit_plan','fill_in_why','fill_out_why','unresolved','expiry')
out={}
for f in sorted(glob.glob(P+'2026-1[12]-??.json')):
    d=os.path.basename(f)[:10]
    if d<'2026-11-09': continue
    j=json.load(open(f,encoding='utf-8'))
    if d=='2026-11-09': print(list(j)[:20], type(j))
    bs=j.get('books',j); r={}
    for n,b in (bs.items() if isinstance(bs,dict) else ((x['name'],x) for x in bs)):
        if not isinstance(b,dict) or 'trades' not in b: continue
        r[n]=dict(capital=b.get('capital'),pos=bool(b.get('pos')),owner=b.get('owner'),orb_done=b.get('orb_done'),council=bool((b.get('p')or{}).get('council')),trades=[{k:t.get(k) for k in F if t.get(k) is not None} for t in b['trades']])
    ev={}
    for g in glob.glob(P+f'*_{d}.jsonl'):
        n=os.path.basename(g)[:-17]
        if not n.startswith(('conductor','trial')): continue
        L=[]
        for l in open(g,encoding='utf-8'):
            if '"event": "flat"' in l or '"event": "path"' in l: continue
            try: L.append(json.loads(l))
            except ValueError: L.append(dict(event='TORN'))
        ev[n]=L
    out[d]=dict(books=r,ev=ev); print(d,len(r),len(ev),sum(len(x['trades']) for x in r.values()),flush=True); del j
pickle.dump(out,open('ex.pkl','wb'))
