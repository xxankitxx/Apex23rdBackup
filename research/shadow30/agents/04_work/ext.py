import json,os,pickle
W='D:/ApexOptions/research/shadow30/agents/04_work/'; BK='spot_dual spot_dual_rg spot_dual_lvl lvl_trail lvl_trail_re lvl_trail_rx lvl_trail_rx_c10 lvl_trail_rx_be lvl_trail_be spot_pb45 spot_dc12_t12 random_entry'.split()
K='key rr strike expiry entry entry_bid entry_ask t_in t_out exit exit_trigger_t trigger_t spot_in pb lv_ahead reason ret_pct ep_type dte_in best_spot why trig_str hold_s time_in time_out'.split()
o=[]
for f in sorted(os.listdir('D:/ApexOptions/data/paper')):
    if len(f)==15 and f.endswith('.json') and f[:4]=='2026' and '2026-10-19'<=f[:10]<='2026-12-24':
        d=json.load(open('D:/ApexOptions/data/paper/'+f,encoding='utf-8')); d=d.get('books',d)
        for b in BK:
            for t in (d.get(b) or {}).get('trades',[]): o.append(dict({k:t.get(k) for k in K},day=f[:10],book=b))
pickle.dump(o,open(W+'raw.pkl','wb')); print(len(o))
import collections; c=collections.Counter((x['book'],x['lv_ahead'] is not None,x['pb'] is not None) for x in o); print(*sorted(c.items()),sep='\n')
