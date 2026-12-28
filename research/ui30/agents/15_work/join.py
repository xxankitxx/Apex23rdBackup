"""One row per minute of each 24 Dec trade: what every panel said at that moment. Read only."""
import json,sys,csv,bisect,time
sys.path.insert(0,'.')
from apex.engine import agree as A
day='2026-12-24'
ev=[json.loads(l) for l in open(f'data/evidence/{day}.jsonl',encoding='utf-8')]
ev=[x for x in ev if x.get('trade')]
rd=[json.loads(l) for l in open(f'data/paper/readings_{day}.jsonl',encoding='utf-8')]
cm=[json.loads(l) for l in open(f'data/paper/commentary_{day}.jsonl',encoding='utf-8')]
cd=[json.loads(l) for l in open(f'data/paper/conductor_{day}.jsonl',encoding='utf-8')]
paths=[x for x in cd if x.get('event')=='path']; exits=[x for x in cd if x.get('event')=='exit']
J=json.load(open(f'data/paper/{day}.json',encoding='utf-8'))
books={k:v.get('trades') or [] for k,v in J.items() if isinstance(v,dict)}
voices={k:v for k,v in books.items() if A.is_voice(k)}
tbl=(A.load('data/learning/agree.json') or {}).get('table')
evt=[x['at'] for x in ev]
rows=[]
for e in [x for x in cd if x.get('event')=='entry']:
    x1=next(x for x in exits if x['key']==e['key'] and x['t']>e['t'])
    tid=round(e['t'])
    side=e['key'].split('|')[-1]
    for m in [r for r in rd if r.get('held') and abs(r['held']['t_in']-e['t'])<1.5]:
        t=m['ts']; h=m['held']
        c=[d for _,d in h['conditions']]; s=sum(c); cond='FAVOUR' if s>=3 else 'AGAINST' if s<=-3 else 'MIXED'
        v=[x for x in cm if x.get('trade_id')==tid and x['kind']=='verdict' and x['t']<=t]
        rem=[x for x in cm if x.get('trade_id')==tid and x.get('text') and x['kind']!='review' and x['t']<=t]
        a=d=0
        for k,tr in voices.items():
            if k==e['book']: continue
            w=A._view_hist(tr,t)
            if w==side: a+=1
            elif w: d+=1
        ch=A.chance(tbl,a,d,t-e['t'])
        i=bisect.bisect(evt,t)-1
        sc=ev[i]['reading'] if i>=0 and t-evt[i]<5 else None
        p=min(paths,key=lambda x:abs(x['t']-t))
        n=m['now']; ns=n['side']
        rows.append(dict(trade=e['time'],book=e['book'],side=side,t=m['t'],acct_pct=p.get('acct_pct'),end=round(100*(x1['fill_exit']/x1['fill_entry']-1),1),
          cond=cond,cond_net=s,win_p=h['win_chance'].get('p_show'),win_src=h['win_chance'].get('source'),
          side_now=('same' if ns==side else 'other' if ns else 'none'),side_score=n['score'],
          watch=(m['watch'] or {}).get(side),watch_other=(m['watch'] or {}).get('PE' if side=='CE' else 'CE'),
          prem_own=(m['premium'] or {}).get(side),
          six=None if not sc else round(sc[2] if sc[2] is not None else sc[0]),six_word=None if not sc else sc[3],
          verdict=v[-1]['level'] if v else None,vreason=(v[-1]['reason'] if v else '')[:70],
          tone=rem[-1]['tone'] if rem else None,remark=(rem[-1]['text'] if rem else '')[:110],
          agree=a,disagree=d,ag_p=ch and ch['p']))
w=csv.DictWriter(open('research/ui30/agents/15_work/moments.csv','w',newline='',encoding='utf-8'),rows[0].keys());w.writeheader();w.writerows(rows)
for r in rows: print(ascii(' '.join(str(r[k]) for k in('trade','side','t','acct_pct','cond','cond_net','win_p','side_now','side_score','watch','prem_own','six','verdict','tone','agree','disagree','ag_p'))+' | '+r['vreason'][:55]))
