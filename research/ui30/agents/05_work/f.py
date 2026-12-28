import json
c=json.load(open('apex/static/live/trade_card.json',encoding='utf8'));print({k:(v if not isinstance(v,(list,dict)) else type(v).__name__) for k,v in c.items()});print(json.dumps(c.get('headline'))[:700])
a=json.load(open('apex/static/live/agree.json',encoding='utf8'));print(a.get('t'),a.get('day'),a.get('trade'),a.get('chance'),a.get('first'),a.get('last'),str(a.get('path'))[:600])
R=[json.loads(l) for l in open('data/paper/readings_2026-12-24.jsonl',encoding='utf8')]
rows={r[0]:r for r in json.load(open('research/ui30/agents/05_work/rows.json'))}
n=hold=0;ps=[]
for r in R:
    h=r.get('held')
    if not h: continue
    w=h['win_chance']; ps.append((h['t_in'],w['p_show']))
    if h['side']!='CE' or w.get('bid') is None: continue
    left=30*60-(r['ts']-h['t_in']); away=w['bid']-125.15
    lv='NEAR' if away<=.04*w['paid'] or left<300 else 'HOLD'
    T=rows[r['t']][4]; cond=sum(d for _,d in h['conditions'])
    if T<=-20: n+=1; hold+=lv=='HOLD'
    print(r['t'],lv,'bid',w['bid'],'paid',w['paid'],'total',T,'cond',cond,'win',w['p_show'])
print('away',n,'of which voice HOLD',hold)
print('win% changes', sum(a[0]==b[0] and a[1]!=b[1] for a,b in zip(ps,ps[1:])), 'jumps>=15',sum(a[0]==b[0] and abs(a[1]-b[1])>=15 for a,b in zip(ps,ps[1:])))
