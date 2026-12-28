import json
d=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json'))
A=['conductor','conductor_y23','conductor_pf','conductor_p4','conductor_pp']
out={a:d[a] for a in A}
src={k:[t for t in d[k]['trades']] for k in ('apex_edge','spot_orb45','noise_brk','ts_c20_9y','c20_9y')}
json.dump(dict(acc=out,src=src),open('D:/ApexOptions/research/live24dec/agents/18_work/trades.json','w'))
t=out['conductor']['trades'][0]; print({k:(v if len(str(v))<150 else '...') for k,v in t.items()})
F='key t_in t_out trigger_t qty lots slices entry exit fill_entry fill_exit fill_in fill_out fill_in_why fill_out_why fill_in_age buy_fee fees_rs net_rs unpriced depth_buy depth_sell exit_bid exit_ask exit_quote_age exit_trigger_t exit_trigger_px capital_after stale_exit reason'.split()
for a in A:
    for t in out[a]['trades']: print(a,{f:t.get(f) for f in F if t.get(f) is not None})
for k in src:
    for t in src[k]: print('SRC',k,t['key'],t['t_in'],t['t_out'],t['lots'],t['entry'],t['exit'],t['pnl_rs'],t.get('capital_after'))
