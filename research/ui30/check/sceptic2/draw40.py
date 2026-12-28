# 40 session seconds drawn once with my own seed (not the one of ../sceptic/sample.py): 30 with a trade held, 10 without, over the four tapes.
import json, random, gzip
from datetime import datetime
R='D:/ApexOptions/'
T=json.load(open(R+'data/paper/2026-12-24.json',encoding='utf-8'))['conductor']['trades']
clock=lambda t:datetime.fromtimestamp(t).strftime('%H:%M:%S')
tapes={}
for n in ('apex','orb','loss','ce'):
    h=json.load(open(R+f'research/ui30/rig/tape/{n}/head.json',encoding='utf-8')); tapes[n]=(h['first'],h['last'],len(h['minutes']))
print({k:(clock(a),clock(b),m) for k,(a,b,m) in tapes.items()})
trades=dict(zip(('apex','orb','loss','ce'),T))
for k,t in trades.items(): print(k,t['src'],t['strike'],t['rr'],t['qty'],clock(t['t_in']),clock(t['t_out']),t['reason'][:40],t['net_rs'])
r=random.Random(8242612); out=[]
for k,n in (('apex',8),('orb',8),('loss',6),('ce',8)):
    t=trades[k]; pool=range(int(t['t_in'])+1,int(t['t_out']))
    out+=[dict(tape=k,held=True,t=x,at=clock(x)) for x in sorted(r.sample(pool,n))]
for k,n in (('apex',3),('orb',4),('loss',2),('ce',1)):
    a,b,_=tapes[k]; pool=[x for x in range(int(a)+2,int(b)-2) if not any(t['t_in']-1<=x<=t['t_out']+1 for t in T)]
    out+=[dict(tape=k,held=False,t=x,at=clock(x)) for x in sorted(r.sample(pool,n))]
json.dump(out,open('forty.json','w'),indent=0)
print(len(out),' '.join(('' if x['held'] else 'flat ')+x['tape']+'@'+x['at'] for x in out))
