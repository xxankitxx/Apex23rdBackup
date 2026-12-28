import json,sys,pandas as pd,glob; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
P=int(sys.argv[1]); o=[]
for d in L.ALL[P::3]:
    b=json.loads(open(f'D:/ApexOptions/data/paper/{d}.json','rb').read()); b=b.get('books',b)
    for k,v in b.items():
        if isinstance(v,dict):
            for t in v.get('trades',[]):
                if t.get('t_in'): o.append((d,k,round(t['t_in'],2),t.get('entry_ask'),t.get('exit_bid'),t.get('entry'),t.get('exit'),(t.get('signal_trig') or {}).get('z'),(t.get('signal') or {}).get('z')))
pd.DataFrame(o,columns='day book k ask bid entry exit zt zf'.split()).to_pickle(f'D:/ApexOptions/research/loss30/agents/29_work/raw{P}.pkl'); print(len(o))
