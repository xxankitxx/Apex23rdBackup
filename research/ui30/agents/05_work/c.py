# recompute the call total each minute while held on 24 Dec from the two recordings (desks reading not recorded, so up to 8 of 9)
import json,re,collections,bisect
E=[json.loads(l) for l in open('data/evidence/2026-12-24.jsonl',encoding='utf8')]
E=[r for r in E if r['trade']]
at=[r['at'] for r in E]
R=[json.loads(l) for l in open('data/paper/readings_2026-12-24.jsonl',encoding='utf8')]
u=lambda x:max(-1,min(1,x))
rows=[]
for r in R:
    h=r.get('held')
    if not h: continue
    i=bisect.bisect(at,r['ts'])-1
    e=E[i] if i>=0 and abs(at[i]-r['ts'])<=3 and E[i]['trade'][0]==h['key'] else None
    side=h['side'];strike=int(h['key'].split('|')[3]);sg=1 if side=='CE' else -1
    x=dict.fromkeys(['evidence','forecast','conditions','sidenow','books','sidewatch','premium','lab'])
    if e and e['reading'][1]>=25: x['evidence']=u(e['reading'][0]/e['reading'][1])
    f=(r.get('forecast') or {}).get(side)
    if f and f['strike']==strike: x['forecast']=u((f['up']-f['down'])/.25)
    c=h.get('conditions')
    if c: x['conditions']=sum((d>0)-(d<0) for _,d in c)/len(c)
    n=r['now']
    if n: x['sidenow']=0 if n['side'] is None else (1 if n['side']==side else -1)*min(4,abs(n['score']))/4
    w=(r.get('watch') or {}).get(side); x['sidewatch']={'clear':1,'away':-1,'unsettled':0}.get(w)
    p=r.get('premium')
    if p:
        a,b=bool(p[side]),bool(p['PE' if side=='CE' else 'CE'])
        x['premium']=(0 if a else None) if a==b else (.5 if a else -.5)
    m=re.search(r'(no lean|(slight|clear) lean (up|down))',r.get('lab') or '')
    if m: x['lab']=0 if not m[2] else (1 if (m[3]=='up')==(side=='CE') else -1)*(1 if m[2]=='clear' else .5)
    if e and e.get('peers'):
        s=[q['state'] for q in e['peers']['rows']];a,b=s.count('for'),s.count('against')
        if a+b:x['books']=(a-b)/(a+b)
    v={k:q for k,q in x.items() if q is not None}
    tot=100*sum(v.values())/len(v)
    wc=h['win_chance'];
    rows.append((r['t'],side,strike,h['src'],round(tot),len(v),x,wc.get('p_show'),wc.get('gain_pct'),e and e['reading'],n))
B=lambda t:'HOLD' if t>=20 else 'STAY AWAY' if t<=-20 else 'HOLD WEAK'
C=collections.Counter()
for t,side,k,src,tot,n,x,wc,g,e,nw in rows:
    cs=round(5*x['conditions']) if x['conditions'] is not None else None
    sc=round(e[2]) if e and e[2] is not None else None
    print(t,k,side,src,'tot',tot,n,B(tot),'six',sc,'win',wc,'gain',g,{a:(None if b is None else round(100*b)) for a,b in x.items()})
    C['n']+=1; C[B(tot)]+=1; C['nread',n]+=1
    if sc is not None:
        C['six shown']+=1
        if (sc>0)!=(tot>0) and sc and tot: C['two scores opposite sign']+=1
        if abs(sc-tot)>=20: C['two scores 20+ apart']+=1
    if tot<=-20 and wc and wc>=50: C['STAY AWAY & win>=50']+=1
    if tot>=20 and wc and wc<50: C['HOLD green & win<50']+=1
    if tot<20: C['HOLD pill voice & call not HOLD']+=1
    vals=[b for b in x.values() if b is not None]
    if any(b>=.5 for b in vals) and any(b<=-.5 for b in vals): C['one strong for & one strong against']+=1
    if g is not None and g>0 and tot<0:C['in gain, total neg']+=1
    if g is not None and g<0 and tot>0:C['in loss, total pos']+=1
    if x['conditions'] is not None and x['sidenow'] is not None and x['conditions']*x['sidenow']<0:C['cond vs sidenow opposite']+=1
    r=[int(100*b+(.5 if b>=0 else -.5)) for b in vals]
print(C)
json.dump(rows,open('research/ui30/agents/05_work/rows.json','w'))
