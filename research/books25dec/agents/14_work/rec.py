# pull the few extra record fields the shared table lacks
import json,glob,os,pandas as pd
rows=[]
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-??-??.json')):
    d=os.path.basename(p)[:10]; j=json.load(open(p,encoding='utf-8'))
    for b,v in j.items():
        if not isinstance(v,dict): continue
        P=v.get('p') or {}
        for n,t in enumerate(v.get('trades') or []):
            rows.append(dict(day=d,book=b,n=n,rr=t.get('rr'),strike=t.get('strike'),t_in=t.get('t_in'),t_out=t.get('t_out'),trig=t.get('trigger_t'),xtrig=t.get('exit_trigger_t'),
              entry=t.get('entry'),exit=t.get('exit'),ask=t.get('entry_ask'),xbid=t.get('exit_bid'),ret=t.get('ret_pct'),spot_in=t.get('spot_in'),best_spot=t.get('best_spot'),cap=t.get('capital_after'),
              ep=t.get('ep_type'),reason=t.get('reason'),why=str(t.get('why'))[:120],fut_in=t.get('fut_in'),src=t.get('src'),
              c_cool=P.get('cooldown_s'),c_stop=P.get('day_stop_pct'),c_streak=P.get('no_streak_pause'),qty=t.get('qty')))
d=pd.DataFrame(rows); d.to_pickle('D:/ApexOptions/research/books25dec/agents/14_work/rec.pkl'); print(len(d))
