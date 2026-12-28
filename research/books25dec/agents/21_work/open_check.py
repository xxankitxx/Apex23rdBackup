import sys; sys.path.insert(0,'../20_work')
import env,json,re,types,datetime as dt,numpy as np
from collections import deque
from apex import config
import apex.engine_main as EM, bench as B
from apex.engine import daystate
def mk():
    o=types.SimpleNamespace(_basis_hist=deque(),_sp_chg=None,_spot_bad='',spot_hist=deque(),weather=None,spot_id=0); o.ev=lambda *a:None
    o._add_spot=types.MethodType(EM.Engine._add_spot,o); o.impulse=types.SimpleNamespace(add=lambda t,p:None); return o
print('day       refused_s(first 60)  put_back  range full / stage / live-before   hi lo')
for d in B.days():
    try: ev=[json.loads(l) for l in open(f'D:/ApexOptions/data/paper/events_{d}.jsonl',encoding='utf-8') if 'NIFTY index' in l]
    except OSError: continue
    base=dt.datetime.fromisoformat(d+'T09:15:00').replace(tzinfo=config.IST).timestamp()
    ev=[(e['mkt_t'],None if 'again' in e['x'] else float(re.search(r'is ([+-]\d+)',e['x']).group(1)) if 'usual' in e['x'] else None,'again' in e['x']) for e in ev if e.get('mkt_t') and e['mkt_t']<base+300]
    if not any(not a for _,_,a in ev): continue
    D=B.day(d); sp=D.spot; s0=D.sec(base)
    o=mk(); o.day_state=daystate.DayState(d); old=daystate.DayState(d); full=daystate.DayState(d); nref=back=0
    for k in range(2700):
        t=base+k+.05; px=float(sp[s0+k])
        if not px>0: continue
        off=None
        for (te,x,ag) in ev:
            if te<=t: off=None if ag else x
        fut=px+(98.0 if off is None else 20+off if abs(off)>80.5 else 101.0)       # live: refused when future-index was >100
        if k>=60 and off is None: fut=px+99.
        o.now_s,o.now_dt=t,dt.datetime.fromtimestamp(t,config.IST)
        EM.Engine._spot_guard(o,t,px,fut,None); full.add(t,px,config.hm(o.now_dt))
        if o._spot_bad: EM.Engine._hold_spot(o,t,px,fut,.2); nref+=1
        else:
            n=len(o.spot_hist); old.add(t,px,config.hm(o.now_dt))
            if EM.Engine._still_learning(o,t,px,fut): continue
            EM.Engine._release_spot(o,t); back+=len(o.spot_hist)-n; EM.Engine._add_spot(o,t,px); 0 and old.add(t,px,config.hm(o.now_dt))
    f=lambda s:(round(s.or_hi,1),round(s.or_lo,1))
    bad=[] if f(full)==f(o.day_state) else ['STAGE RANGE STILL WRONG']
    print(d,f'{nref:4d} {back:4d}',f(full),f(o.day_state),f(old),'start+%ds'%(o.day_state.t0-base),*bad)
