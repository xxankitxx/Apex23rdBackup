"""What the installed test server sent at my 40 seconds, against the raw records of 24 Dec. My own code; nothing taken from nine.mjs or ../sceptic/compare.py."""
import json,sys,glob
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
R='D:/ApexOptions/'; D='2026-12-24'; E='2026-12-29'
clock=lambda t:datetime.fromtimestamp(t).strftime('%H:%M:%S')
got=[o for f in sorted(glob.glob('got_[0-9]*.json'),key=lambda x:int(x[4:-5])) for o in json.load(open(f,encoding='utf-8'))]
rows=[json.loads(l) for l in open(R+f'data/paper/readings_{D}.jsonl',encoding='utf-8')]
P=json.load(open(R+f'data/paper/{D}.json',encoding='utf-8'))
led={}
for l in open(R+f'data/paper/forecasts_{D}.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if not isinstance(r.get('forecast'),dict): continue
    p=r['instrument'].split('|'); led.setdefault((float(p[-2]),p[-1]),[]).append(r)
for v in led.values(): v.sort(key=lambda r:r['issued_t'])
bad=[]; note=[]; n=dict.fromkeys('now cond fc fcnum books watch prem desk lab'.split(),0)
def eq(o,what,a,b):
    if a!=b: bad.append(f"{o['tape']} {clock(o['s']['published_s'])} {what}: served {a!r}  recorded {b!r}")
    return a==b
ACC=P['conductor']['trades']
VOICE=[k for k,b in P.items() if isinstance(b,dict) and 'trades' in b and not k.startswith(('conductor','trial_')) and not k.endswith('#cf') and k not in ('futures_only','random_entry','premium_momentum','RAW','edge_clock','summit_turn')]
def sideof(b,t):
    x=[q for q in P[b]['trades'] if q.get('t_in') is not None and q['t_in']<=t]
    if not x: return None
    q=max(x,key=lambda q:q['t_in'])
    if q.get('t_out') is None or q['t_out']>t: return q['rr']
    return q['rr'] if t-q['t_in']<=600 else None
agesF=[]; exeOK=exeBad=0; later=[]
for o in got:
    s,f=o['s'],o['files']; t=s['published_s']; pos=s.get('pos')
    before=[r for r in rows if r['ts']<=t]; m=before[-1]; nxt=next((r for r in rows if r['ts']>t),None)
    acc=next((x for x in ACC if x['t_in']<=t<x['t_out']),None)
    eq(o,'held',bool(pos),bool(acc)); eq(o,'forty says held',bool(pos),o['held'])
    if acc and pos:
        for k in ('key','strike','rr','expiry','qty','lots','src','t_in','fill_entry','entry','buy_fee','fill_in','spot_in','delta_in'): 
            if k in acc and k in pos: eq(o,'pos.'+k,pos[k],acc[k])
    if t-m['ts']>61: note.append(f"{clock(t)} minute row {t-m['ts']:.0f} s old")
    v=s['voice']
    # 1 which side now
    a=v.get('now'); a=a and dict(score=a['score'],side=a['side'],readings=[[q['key'],q['dir']] for q in a['readings']]); n['now']+=eq(o,'which side now',a,m['now'])
    if a!=m['now'] and nxt and a==nxt['now']: later.append((o['at'],'now'))
    # 2 market conditions: only of this very trade
    c=(v.get('hold') or {}).get('cond'); c=c and [[q['key'],q['dir']] for q in c['readings']]; h=m['held']; w=h['conditions'] if acc and h and h['key']==acc['key'] and h['t_in']==acc['t_in'] else None
    n['cond']+=eq(o,'conditions',c,w)
    if not pos: eq(o,'no conditions while flat',c,None)
    # 3 forecast: each line is a recorded one, the newest of that contract, of the right expiry
    F=s['forecast']; eq(o,'forecast expiry',F['expiry'],E); eq(o,'forecast t',F['t'],t); keys=[(r['strike'],r['side']) for r in F['rows']+F['near']]; eq(o,'one line for each contract',len(keys),len(set(keys)))
    for r in F['rows']+F['near']:
        L=[q for q in led.get((r['strike'],r['side']),[]) if q['issued_t']<=t]; q=L[-1] if L else None; mine=m['forecast'] and m['forecast'].get(r['side'])
        if q and (q['forecast']['pT']['300'],q['forecast']['pA']['300'])==(r['up'],r['down']): agesF.append(t-q['issued_t']); n['fcnum']+=1
        elif mine and mine['strike']==r['strike'] and (mine['up'],mine['down'])==(r['up'],r['down']): agesF.append(t-m['ts']); note.append(f"{clock(t)} {r['strike']:.0f}{r['side']} numbers of the minute row ({t-m['ts']:.0f} s old), newest ledger line {None if not q else round(t-q['issued_t'])} s old"); n['fcnum']+=1
        else:
            i=[k for k,z in enumerate(L) if (z['forecast']['pT']['300'],z['forecast']['pA']['300'])==(r['up'],r['down'])]; L2=[z for z in led.get((r['strike'],r['side']),[]) if z['issued_t']>t and abs(z['forecast']['pT']['300']-r['up'])<1e-9]
            bad.append(f"{o['tape']} {clock(t)} forecast {r['strike']:.0f}{r['side']} {r['tag']} {r['up']},{r['down']} not the newest: newest {q and (round(t-q['issued_t'],1),q['forecast']['pT']['300'],q['forecast']['pA']['300'],q['role'],q['instrument'])}; same numbers in older line {i and [round(t-L[k]['issued_t'],1) for k in i]}, in a LATER line {[clock(z['issued_t']) for z in L2]}")
    # the exe label against the ledger's own label (each 15 s)
    for side in ('CE','PE'):
        got_=next((r['strike'] for r in F['rows'] if r['side']==side and r['tag']=='exe'),None); L=[(q['issued_t'],k[0]) for k,v2 in led.items() if k[1]==side for q in v2 if (q.get('extra') or {}).get('tag')=='exe' and t-16<=q['issued_t']<=t]; say=max(L)[1] if L else None
        if got_ is not None and say is not None: exeOK+=got_==say; exeBad+=got_!=say; got_!=say and note.append(f"{clock(t)} exe {side} served {got_:.0f}, ledger {say:.0f}")
        eq(o,'exe strike '+side,got_,(m['forecast'] or {}).get(side,{}).get('strike'))
    if pos:
        L=[r for r in F['rows'] if (r['strike'],r['side'])==(acc['strike'],acc['rr'])]; n['fc']+=len(L)==1
        if len(L)!=1: note.append(f"{clock(t)} the held contract has {len(L)} forecast lines")
    # 4 other books
    if acc:
        A=f['agree']; y=[k for k in VOICE if k!=acc['src'] and sideof(k,t)==acc['rr']]; z=[k for k in VOICE if k!=acc['src'] and sideof(k,t) not in (None,acc['rr'])]
        g=(sorted(q['book'] for q in A['agree']),sorted(q['book'] for q in A['disagree'])); ok=g==(sorted(y),sorted(z)); n['books']+=ok
        if not ok: bad.append(f"{o['tape']} {clock(t)} other books: served {len(g[0])}/{len(g[1])}, recorded {len(y)}/{len(z)}; only served {set(g[0])-set(y)} {set(g[1])-set(z)}; only recorded {set(y)-set(g[0])} {set(z)-set(g[1])}")
        eq(o,'books file is about this trade',(A['trade']['key'],A['trade']['t_in'],A['trade']['rr'],A['trade']['strike'],A['trade']['book']),(acc['key'],acc['t_in'],acc['rr'],acc['strike'],acc['src'])); eq(o,'books file not from later',A['made']<=t,True)
        K=f['trade_card']; eq(o,'card is about this trade',(K['trade']['t_in'],K['trade']['side'],K['trade']['name']),(acc['t_in'],acc['rr'],acc['key'])); eq(o,'card at most 5.5 s old',0<=t-K['made']<=5.5,True); n['desk']+=1
    # 5 option chart, 6 held-up options, 7 lab
    W=f['side_watch']; n['watch']+=eq(o,'option chart',W and dict(CE=W['calls'],PE=W['puts']),m['watch']); 
    if W: eq(o,'option chart day, expiry, time',(W['day'],W['expiry'],W['made'],W['t']),(D,E,m['ts'],clock(m['ts'])[:5]))
    H=f['premium_hold']; n['prem']+=eq(o,'held-up options',H and {k:sum(1 for e in H['events'] if e['active'] and e['side']==k) for k in ('CE','PE')},m['premium'])
    if H: eq(o,'held-up day, expiry, time',(H['day'],H['expiry'],H['t']),(D,E,clock(m['ts'])[:5]))
    G=f['forecast_lab']; n['lab']+=eq(o,'lab sentence',next((r['text'] for r in G['plain']['rows'] if r['k']=='way'),None) if G else None,m['lab'])
    if G: eq(o,'lab day',G.get('day'),D); note.append(f"{clock(t)} lab t {t-G['t']:+.1f} s") if abs(t-G['t'])>1.5 else None; eq(o,'the lab gives no made-up numbers',[k for k in G if k in ('path','ranges','sim','barrier')],[])
    # the chance on the card: what the engine published in that minute
    if pos and h and h['t_in']==acc['t_in']:
        x,y=pos.get('win_chance') or {},h['win_chance'] or {}
        for k in ('book_won','book_n'):
            if x.get(k)!=y.get(k): note.append(f"{clock(t)} win_chance.{k} served {x.get(k)} recorded {y.get(k)}")
    if f['indicators'] is not None: bad.append('indicators served')
print(len(got),'seconds; equal to the record:',n,'| forecast lines at most %.1f s old'%max(agesF),'| exe label same as the ledger',exeOK,'not',exeBad,'| from a later minute',later)
print(len(bad),'differences'); [print('  ',b) for b in bad[:40]]
print(len(note),'notes'); [print('  ',b) for b in note[:60]]
