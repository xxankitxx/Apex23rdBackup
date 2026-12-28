"""Streams the day files one at a time into small rows. args: first last (index)"""
import json,glob,os,sys,pickle,gc
P='D:/ApexOptions/data/paper/';O='D:/ApexOptions/research/live24dec/agents/02_work/'
W=('fmv300','bn300','breadth_net','breadth_dir','vwap_ext','or45_pos','held_same','held_other','mins_open')
fs=sorted(glob.glob(P+'20??-??-??.json'))[int(sys.argv[1]):int(sys.argv[2])]
for f in fs:
    day=os.path.basename(f)[:10]
    if os.path.exists(O+f'd_{day}.pkl'): continue
    d=json.load(open(f,encoding='utf-8')); o=[]
    for b,x in d.items():
        if not isinstance(x,dict): continue
        for t in x.get('trades') or []:
            r={k:t.get(k) for k in('key','rr','strike','t_in','t_out','entry','entry_ask','exit_bid','ret_pct','fut_in','src','net_rs','net_pct')}
            r['day']=day;r['book']=b;c=t.get('conviction') or {}
            r['conv_v']=c.get('probability_status');r['chips']=c.get('chips')
            w=t.get('weather_trig') or {};r['w']={k:w.get(k) for k in W}
            r['wh']=[{k:(m or {}).get(k) for k in('hold_s','gain_pct','fmv300','bn300','breadth_net','vwap_ext','or45_pos','mark')} for m in (t.get('weather_hold') or []) if isinstance(m,dict)]
            if len(o)==0 and t.get('weather_hold') and f==fs[-1]: print(list(t['weather_hold'][0]))
            o.append(r)
    pickle.dump(o,open(O+f'd_{day}.pkl','wb')); print(day,len(o),flush=True); del d; gc.collect()
