"""A third calculation, straight from the raw files of 24 Dec (evidence, minute rows, forecast record, paper day), not from the test server and not with any code of the page or the calculator.
Only the desks are taken from the served trade card: no raw file keeps them for every second.  py -3.13 third.py"""
import json,sys,bisect
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
R='D:/ApexOptions/';D='2026-12-24';clock=lambda t:datetime.fromtimestamp(t).strftime('%H:%M:%S')
mine=json.load(open('mine.json',encoding='utf-8'));held=[m for m in mine if m['held']];want={int(m['t']):m for m in held}|{int(m['t'])-1:m for m in held}
ev={}
for l in open(R+f'data/evidence/{D}.jsonl',encoding='utf-8'):                    # 70 MB, line by line, a text filter first
    i=l.find('"at":');t=int(float(l[i+5:i+22].split(',')[0]))
    if t in want: r=json.loads(l); ev[t]=r
rows=[json.loads(l) for l in open(R+f'data/paper/readings_{D}.jsonl',encoding='utf-8')];TS=[r['ts'] for r in rows]
P=json.load(open(R+f'data/paper/{D}.json',encoding='utf-8'));ACC=P['conductor']['trades']
VOICE=[k for k,b in P.items() if isinstance(b,dict) and 'trades' in b and not k.startswith(('conductor','trial_')) and not k.endswith('#cf') and k not in ('futures_only','random_entry','premium_momentum','RAW','edge_clock','summit_turn')]
F={}
for l in open(R+f'data/paper/forecasts_{D}.jsonl',encoding='utf-8'):
    r=json.loads(l);s=r['instrument'].split('|');F.setdefault((float(s[-2]),s[-1]),[]).append((r['issued_t'],r['forecast']['pT']['300'],r['forecast']['pA']['300'],len(s)))
for v in F.values(): v.sort()
ALL=sorted(z[0] for v in F.values() for z in v)
def books(t,me,rr):
    a=d=0
    for k in VOICE:
        if k==me: continue
        x=[q for q in P[k]['trades'] if q.get('t_in') and q['t_in']<=t]
        if not x: continue
        q=max(x,key=lambda q:q['t_in'])
        if (q.get('t_out') or 9e12)>t or t-q['t_in']<=600: a+=q['rr']==rr; d+=q['rr']!=rr
    return (a-d)/(a+d) if a+d else None
bad=0;ex=[];worst=0
for m in held:
    t=m['t'];acc=next(x for x in ACC if x['t_in']<=t<x['t_out']);rr=acc['rr'];s=1 if rr=='CE' else -1;r=rows[bisect.bisect_right(TS,t)-1];v={}
    e=ev.get(int(t)) or ev.get(int(t)-1);n,c=e['reading'][0],e['reading'][1];assert e['contract'][:3]==[acc['strike'],rr,acc['qty']],(e['contract'],acc['strike'])
    v['evidence']=max(-1,min(1,n/c)) if c>=25 else None
    v['conditions']=sum((x>0)-(x<0) for _,x in r['held']['conditions'])/len(r['held']['conditions']) if r['held'] and r['held']['t_in']==acc['t_in'] and r['held'].get('conditions') else None
    N=r['now'];v['sidenow']=(0 if not N['side'] else (s if N['side']=='CE' else -s))*min(4,abs(N['score']))/4 if N else None
    v['books']=books(t,acc['src'],rr)
    w=(r['watch'] or {}).get(rr);v['sidewatch']={'clear':1,'away':-1,'unsettled':0}.get(w)
    h=r['premium'];mx=h and (h['CE']>0,h['PE']>0);v['premium']=None if not h or mx==(False,False) else 0 if mx==(True,True) else .5 if h[rr]>0 else -.5
    i=bisect.bisect_right(ALL,t)-1;L=[z for z in F[(acc['strike'],rr)] if z[0]<=t];q=L[-1] if L else None
    v['forecast']=max(-1,min(1,(q[1]-q[2])/.25)) if q and t-ALL[i]<=15.5 and t-q[0]<=35 else None
    v['desks']=m['row']['desks'];v['lab']=None
    a=[x for x in v.values() if x is not None];tot=100*sum(a)/len(a);g=abs(tot-m['total']);worst=max(worst,g)
    d=[f"{k}: raw {None if v[k] is None else round(v[k],4)} calculator {None if m['row'][k] is None else round(m['row'][k],4)}" for k in v if (v[k] is None)!=(m['row'][k] is None) or v[k] is not None and abs(v[k]-m['row'][k])>6e-4]
    bad+=bool(d);d and ex.append((clock(t),round(tot,2),round(m['total'],2),d))
print(len(held),'held seconds: total from the raw files against the calculator on what the server sent; with a reading that differs:',bad,'; largest difference of the total %.2f'%worst);[print('  ',x) for x in ex]
