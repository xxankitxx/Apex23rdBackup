"""Agent 26 on agent 04, section 5: every floor field of 23 and 24 December, found by name, and what became of those trades."""
from c import fee
import json,collections
R='D:/ApexOptions/'; keys=collections.Counter(); seen={}
def num(x): return isinstance(x,(int,float)) and not isinstance(x,bool)
for day in ('2026-12-23','2026-12-24'):
    js=json.loads(open(R+f'data/paper/{day}.json','rb').read())
    for k,b in js.items():
        if not isinstance(b,dict): continue
        for t in b.get('trades') or []:
            ru=t.get('rules') or {}
            for d,p in ((t,''),(ru,'rules.')):
                for kk,v in d.items():
                    if any(w in kk.lower() for w in('floor','lock','be_','cushion','earned')) and v not in (None,False,'',0): keys[p+kk]+=1
            e=float(t['entry']); c=[]
            if t.get('lock_armed') and num(t.get('lock_floor')): c.append((t['lock_floor'],'LOCK'))
            if num(t.get('earned_floor_val')): c.append((t['earned_floor_val'],'earned'))
            if num(t.get('earned_floor_pct')): c.append((e*(1+t['earned_floor_pct']/100),'earned%'))
            if num(ru.get('floor_px')): c.append((ru['floor_px'],'rules'))
            if t.get('pair_floor_armed') is not None: c.append((e*1.03,'pair floor'))
            if not c: continue
            fl,kind=max(c); q=int(t['qty']); tf=bool(t.get('true_fill')); paid=float(t['fill_entry']) if tf else float(t.get('entry_ask') or e); sold=float(t['fill_exit']) if tf else float(t.get('exit_bid') or t['exit'])
            net=float(t['net_rs']) if tf else (sold-paid)*q-fee(paid*q,q,True,day)-fee(sold*q,q,False,day)
            if fl>=paid: seen.setdefault((day,t['key'],t['time_in'],round(e,2),str(t['reason'])[:24]),[]).append((k,round(100*net/(paid*q),2),kind,round(fl,2),round(paid,2),round(sold,2),tf))
print(keys.most_common(30)); lost={k:v for k,v in seen.items() if min(x[1] for x in v)<0}
print('different trades with a floor at or above the price paid',len(seen),'| lost',len(lost))
for k,v in sorted(lost.items()): print(k,len(v),v[0],[x[0] for x in v][:6])
A=('conductor','conductor_y23','conductor_pf','conductor_p4','conductor_pp','conductor_pl','trial_summit','trial_plan_pressure','trial_entry')
for k,v in sorted(seen.items()):
    a=[x for x in v if x[0] in A]
    if a: print('account:',k[0],k[2],k[4],[(x[0],x[1],x[2],x[3]) for x in a])
