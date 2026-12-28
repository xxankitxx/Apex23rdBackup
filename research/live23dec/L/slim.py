"""trades.jsonl (from extract.py) -> slim.pkl: only the fields SCORES.md uses."""
import json,pickle,os
D='D:/ApexOptions/research/live23dec/L/'
W=('fmv300','bn300','breadth_net','breadth_dir','vwap_ext','or45_pos','held_same','held_other','mins_open')
o=[]
for l in open(D+'trades.jsonl',encoding='utf-8'):
    t=json.loads(l)
    r={k:t.get(k) for k in('day','book','key','rr','strike','t_in','t_out','trigger_t','entry','entry_ask','exit_bid','ret_pct','fut_in','src','dte_in')}
    c=t.get('conv') or {}
    r['conv_v']=c.get('probability_status'); r['chips']=c.get('chips'); cc=c.get('cc'); r['cc']=(cc or {}).get('chips') if isinstance(cc,dict) else None
    w=t.get('weather_trig') or {}; r['w']={k:w.get(k) for k in W}
    o.append(r)
pickle.dump(o,open(D+'slim.pkl','wb')); print(len(o))
