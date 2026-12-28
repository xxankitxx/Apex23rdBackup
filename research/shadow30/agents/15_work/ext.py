import json,os,re,pandas as pd
P='D:/ApexOptions/data/paper/'; out=[]
import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench as B
for d in B.days():
    f=P+d+'.json'
    if not os.path.exists(f): print('no',d); continue
    j=json.load(open(f))
    for b,x in j.items():
        if not isinstance(x,dict) or 'trades' not in x: continue
        for t in x['trades']:
            out.append((d,b,t.get('key'),t.get('t_in'),t.get('trigger_t'),t.get('t_out'),t.get('src'),t.get('spot_in'),t.get('entry'),t.get('exit'),t.get('ret_pct'),t.get('fill_entry'),t.get('fill_exit'),t.get('net_rs'),t.get('adjustment')))
    del j
pd.DataFrame(out,columns='day book key t_in trig t_out src spot_in entry exit ret fill_entry fill_exit net_rs adj'.split()).to_pickle('raw.pkl')
