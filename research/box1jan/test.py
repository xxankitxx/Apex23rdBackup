import pickle, numpy as np
from pathlib import Path
from noise import stall, paired
T={k:pickle.loads(Path(__file__).with_name(k+".pkl").read_bytes()) for k in("older","recent")}
for v in T.values():
    for d, _, q in v:
        if any(not t.get("f") for t in q):
            raise ValueError(f"Missing completed pre-entry bars on {d}. Study is incomplete.")
for v in T.values():
    for d,x,q in v:
        pv=None; n=0
        for t in q:
            t['flip']=t['same']=False; t['nth']=0
            if t['b']=='apex_edge':
                n+=1; t['nth']=n
                if pv and t['i']-pv['i']<5400: t['flip']=pv['rr']!=t['rr']; t['same']=not t['flip']
                pv=t
            # opposite-side buy inside the same box: day range has not grown by 15 % since the last Pullback signal
def grow(q):
    pv=None
    for t in q:
        t['box']=False
        if t['b']!='apex_edge': continue
        if pv and t['f']['day_rng']<1.10*pv['f']['day_rng']: t['box']=True
        pv=t
for v in T.values():
    for d,x,q in v: grow(q)
def s(a):
    a=np.array(a,float)
    if len(a)<3: return f"n {len(a):4}            "
    return f"n {len(a):4} lost {100*(a<=0).mean():3.0f}% avg {a.mean():+5.2f} ±{1.96*a.std()/len(a)**.5:4.2f}"
pb={k:[t for d,x,q in v for t in q if t['b']=='apex_edge'] for k,v in T.items()}
orb={k:[t for d,x,q in v for t in q if t['b']!='apex_edge'] for k,v in T.items()}
def row(n,g,src=pb): print(f"{n:46}",' | '.join(s([t['ret'] for t in src[k] if g(t)]) for k in src))
print(f"{'PULLBACK':46} older two years (rebuilt)               | recorded since 9 Nov")
row('all',lambda t:1)
F=lambda k:(lambda t:t['f'][k])
row('impulse made the day high/low',lambda t:t['f']['new_day_ext']); row('  not (inside the day range)',lambda t:not t['f']['new_day_ext'])
row('broke the 45 min before it',lambda t:t['f']['broke']); row('  did not',lambda t:t['f']['broke'] is False)
row('opposite side to last signal <90 min',lambda t:t['flip']); row('  same side <90 min',lambda t:t['same'])
row('same box: day range grew <10 % since last',lambda t:t['box']); row('  box and flip',lambda t:t['box'] and t['flip'])
for n in(1,2,3): row(f'signal no. {n}',lambda t:t['nth']==n)
row('signal no. 4+',lambda t:t['nth']>=4)
for a,b in((0,10),(10,20),(20,45)): row(f'impulse took {a}-{b} min',lambda t:a<=t['f']['imp_min']<b)
for a,b in((0,5),(5,15),(15,45)): row(f'pullback took {a}-{b} min',lambda t:a<=t['f']['pull_min']<b)
for a,b in((0,75),(75,100),(100,999)): row(f'impulse {a}-{b} pts',lambda t:a<=t['f']['rng']<b)
row('with the day (side of open)',lambda t:t['f']['day_side']>0); row('  against the day',lambda t:t['f']['day_side']<=0)
row('right side of average price',lambda t:t['f']['avg_side']>0); row('  wrong side',lambda t:t['f']['avg_side']<=0)
for a,b in((10,60),(60,120),(120,240),(240,400)): row(f'bought {a}-{b} min after open',lambda t:a<=t['f']['m']<b)
row('ended at the 30 min limit',lambda t:'TIME' in t['why'].upper()); 
for k in pb: print('reasons',k,{w:s([t['ret'] for t in pb[k] if t['why'].split()[0]==w]) for w in {t['why'].split()[0] for t in pb[k]}})
print('\nOPENING RANGE'); row('all',lambda t:1,orb)
row('bought by 10:30',lambda t:t['f']['m']<75,orb); row('10:30-12',lambda t:75<=t['f']['m']<165,orb); row('after 12',lambda t:t['f']['m']>=165,orb)
print('\nSTALL PRICE PROXY (Pullback, last complete bar by deadline, execution unverified)')
for mode in('best','now'):
  for T0 in(5,10,15,20,25):
    for g in((0,3,5,8) if mode=='best' else (-5,0,3)):
        o=[]
        for k in pb:
            a,b=paired([t['ret'] for t in pb[k]], [stall(t,T0,g,mode,.51 if k=='older' else .50) for t in pb[k]])
            if not len(a):
                o.append("no complete pairs")
                continue
            z=b-a; c=z!=0
            o.append(f"cut {c.sum():3} change {z.mean():+5.2f} ±{1.96*z.std()/len(z)**.5:4.2f} lost {100*(b<=0).mean():3.0f}% avg {b.mean():+5.2f} unpaired {len(pb[k])-len(a)}")
        print(f"min {T0:2} {'best so far' if mode=='best' else 'price now'} < {g:+} %".ljust(34),' | '.join(o))
