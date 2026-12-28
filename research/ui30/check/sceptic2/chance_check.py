"""The chance on the test server (rig/chance.mjs) against the engine's own function (apex/engine/summit_odds.py chance) on every held publication, and against the 77 recorded minutes of 24 Dec.
   node chance_dump.mjs ../../rig TAPE [FROM TO]  (all four tapes)  then  py -3.13 chance_check.py"""
import json,sys,os
from collections import Counter
os.environ['APEX_PORT']='8851';sys.dont_write_bytecode=True;sys.path.insert(0,'D:/ApexOptions')
from apex.engine import summit_odds as so
D='2026-12-24';L=[json.loads(l) for l in open('chance.jsonl',encoding='utf-8') if l.strip()];bad=[];src=Counter()
for o in L:
    q=o['q'] and dict(key=o['key'],bid=o['q'][0],ask=o['q'][1],age=o['q'][2]);w=so.chance(D,dict(src=o['src'],t_in=o['t_in'],entry_ask=o['entry_ask'],key=o['key'],expiry=o['expiry']),q,o['t'],blackout=o['bl'],pair=True)
    w=json.loads(json.dumps(w));src[(w['source'],w.get('reason'))]+=1
    if w!=o['w']:
        d={k:(o['w'].get(k),w.get(k)) for k in set(w)|set(o['w']) if o['w'].get(k)!=w.get(k)};bad.append((o['t'],d))
print(len(L),'held publications; unlike the Python function:',len(bad),bad[:3]);print(dict(src))
print('shown before by the tape: ',Counter((o['src'],o['old'][1],o['old'][2]) for o in L)); 
g=[abs(o['old'][0]-o['w']['p_show']) for o in L if o['old'][0] is not None and o['w']['p_show'] is not None];g.sort();print('the old number was off by: middle %.1f, 90th %.1f, worst %.1f points'%(g[len(g)//2],g[int(.9*len(g))],g[-1]))
rows=[json.loads(l) for l in open(f'D:/ApexOptions/data/paper/readings_{D}.jsonl',encoding='utf-8')];n=same=0;ex=[];T={round(o['t']*2):o for o in L}
for r in rows:
    h=r['held']
    if not h: continue
    o=min((T[k] for k in range(round(r['ts']*2)-2,round(r['ts']*2)+2) if k in T),key=lambda o:abs(o['t']-r['ts']),default=None)
    if not o or abs(o['t_in']-h['t_in'])>1e-3: continue
    n+=1;a,b=o['w'],h['win_chance'];ok=(a['source'],a['p_show'],a['book_won'],a['book_n'],a['trades'],a['last'],a.get('paid'))==(b['source'],b['p_show'],b['book_won'],b['book_n'],b['trades'],b['last'],b.get('paid'));same+=ok
    if not ok: ex.append((round(r['ts']%86400),a['p_show'],b['p_show'],a.get('bid'),b.get('bid')))
print('recorded minutes with a taped second beside them:',n,'same chance, count, days and price paid:',same,ex)
