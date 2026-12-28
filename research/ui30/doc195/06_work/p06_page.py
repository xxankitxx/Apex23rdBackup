"""195M read as text: every one of the 334 rows against 195G, and all its tags and counts. No browser."""
import hdr, re, html, csv, json, collections
P='D:/ApexOptions/docs/'
src=open(P+'195M_SEARCHABLE_TRADE_REVIEW_25DEC.html',encoding='utf-8').read()
G=list(csv.DictReader(open(P+'195G_ACCOUNT_FILLS_25DEC.csv',encoding='utf-8-sig')))
L=list(csv.DictReader(open(P+'195L_SIZE_CHECKPOINTS_25DEC.csv',encoding='utf-8-sig')))
Ld={(r['session'],r['time_in'],r['key'],r['paid_per_unit']):r for r in L}
I={r['date']:r for r in csv.DictReader(open(P+'195I_DAY_RESULTS_25DEC.csv',encoding='utf-8-sig'))}
blocks=re.findall(r'<details data-date="([^"]*)" data-state="([^"]*)">(.*?)</details>',src,re.S)
strip=lambda s:html.unescape(re.sub(r'<[^>]+>','',s)).strip()
num=lambda s:float(s.replace('−','-').replace('+','').replace(',','').replace('%','').replace('₹','')) if s not in('—','') else None
def pair(b,label):
    m=re.search(r'<small>'+re.escape(label)+r'</small><b[^>]*>(.*?)</b>([^<]*)',b,re.S); return (strip(m.group(1)),strip(m.group(2))) if m else (None,None)
R=[]
for day,state,b in blocks:
    head=re.search(r'<summary>\s*<span><small>([^<]*)</small><b>([^<]*)</b></span><span><small>([\d,]+) units · (\w+)</small><b>([^<]*)</b></span>',b)
    r=dict(day=day,state=state.split(),day2=head.group(1),time=head.group(2),qty=int(head.group(3).replace(',','')),source=head.group(4),opt=head.group(5))
    r['path']=pair(b,'Price path')[0]; r['first']=pair(b,'First mark')[0]; r['best']=pair(b,'Best bid move')[0]; r['out']=pair(b,'Outcome ₹')[0]
    r['sup'],r['supn']=pair(b,'Support'); r['res'],r['resn']=pair(b,'Resistance'); r['ps'],_=pair(b,'Paid → sold'); r['book'],r['basis']=pair(b,'Source · account file')
    m=re.search(r'<p><b>([^<]*?) · (.*?)</b> · ([^<]*)</p><p>([^<]*)</p>',b,re.S); r['tout'],r['reason'],r['key'],r['advice']=[strip(x) for x in m.groups()]
    r['steps']={k:strip(v) for k,v in re.findall(r'<small>(\d+) s</small><b[^>]*>(.*?)</b>',b)}
    m=re.search(r'Session result <b[^>]*>(.*?)</b> · high after closed trades <b class="(\w*)">(.*?)</b> · longest interval without a qualified quote ([^·]*) · ([^<]*?)\.?</p>',b,re.S); r['sess'],r['peakcls'],r['peak'],r['hole'],r['q']=[strip(x) for x in m.groups()]
    r['fulltxt']=re.sub(r'\s+',' ',strip(b)); R.append(r)
print('rows on the page',len(R),'rows in 195G',len(G),'distinct days',len({r['day'] for r in R}))
key=lambda d,t,k,p:(d,t,k,round(float(p),2)); Gd=collections.defaultdict(list)
for g in G: Gd[key(g['session'],g['time_in'],g['key'],g['paid_per_unit'])].append(g)
bad=collections.Counter(); ex={}
def chk(n,a,b,tol=.0051):
    x,y=(num(a) if isinstance(a,str) else a),b
    good=(x is None and y in(None,'')) or (x is not None and y not in(None,'') and abs(x-float(y))<=tol)
    if not good: bad[n]+=1; ex.setdefault(n,(a,b))
for r in R:
    paid,sold=[x.strip() for x in r['ps'].split('→')]; c=Gd.get(key(r['day'],r['time'],r['key'],num(paid)),[])
    if len(c)!=1: bad['row not found once in 195G']+=1; ex.setdefault('row',(r['day'],r['time'],len(c))); continue
    g=c[0]; r['g']=g
    chk('paid',paid,g['paid_per_unit']);chk('sold',sold,g['sold_per_unit']);chk('units',float(r['qty']),g['qty']);chk('outcome',r['out'],g['outcome_rs']);chk('first mark',r['first'],g['first_net_rs']);chk('best bid move',r['best'],g['high_bid_pct'])
    chk('support',r['sup'],g['support']);chk('resistance',r['res'],g['resistance'])
    for a,b in(('book',g['src'] or g['book']),('basis',g['basis']),('tout',g['time_out']),('reason',g['reason']),('supn',g['support_label']),('resn',g['resistance_label'])):
        if (r[a] or '').replace('—','')!=(b or '').strip(): bad[a]+=1; ex.setdefault(a,(r[a],b))
    l=Ld.get((g['session'],g['time_in'],g['key'],g['paid_per_unit']))
    for h in('15','30','60','120','300'): chk('sale at '+h+' s',r['steps'][h],l['net_'+h])
    chk('session result',r['sess'],I[r['day']]['result_rs']); chk('session high',r['peak'],I[r['day']]['closed_peak'])
print('differences page against 195G / 195L / 195I:',dict(bad),ex)
json.dump([{k:v for k,v in r.items() if k!='g'} for r in R],open('page_rows.json','w',encoding='utf-8'),ensure_ascii=False)
tags=collections.Counter(t for r in R for t in r['state']); print('tags',dict(tags)); print('path',dict(collections.Counter(r['path'] for r in R)))
fl=[r for r in R if 'flags' in r['state']]; print('flagged',len(fl),'of them losses that carry a best bid move of 5 % or more',sum(1 for r in fl if 'loss' in r['state'] and (num(r['best']) or -99)>=5),'and never above cost',sum(1 for r in fl if 'loss' in r['state'] and float(r['g']['best_net_rs'] or 0)<=0))
print('deep recovery without the recovery tag',sum(1 for r in R if r['path']=='Deep recovery' and 'recovery' not in r['state']))
print('biggest flagged first marks',sorted(((num(r['first']) or 0,r['day'],r['time'],r['out'],r['best']) for r in fl),key=lambda x:-abs(x[0]))[:6])
print('codes',dict(collections.Counter(r['book'] for r in R)))
print('advice lines',collections.Counter(r['advice'] for r in R).most_common())
print('high after closed trades shown as 0.00 in red',sum(1 for r in R if r['peak']=='0.00' and r['peakcls']=='down'))
print('order inside a day: ascending on',sum(1 for d in {r['day'] for r in R} if (t:=[r['time'] for r in R if r['day']==d])==sorted(t)),'of 46 days; days newest first',[r['day'] for r in R]==sorted((r['day'] for r in R),reverse=True))
