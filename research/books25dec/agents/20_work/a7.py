import env,datetime as dt,types,json
from collections import deque
import test_faults_25dec as F
import apex.engine_main as EM, bench as B
from apex import config
from apex.engine import paper
E=EM.Engine
def pre(o,t,px): o.now_dt=dt.datetime.fromtimestamp(t,config.IST); return E._pre_open_px(o,px)
# every taped day: seconds dropped after 09:15 as "still the price from before the open"
rows=[]
for d in B.days():
    D=B.day(d); b=D.sec(dt.datetime.fromisoformat(d+'T09:15:00').replace(tzinfo=config.IST).timestamp()); o=types.SimpleNamespace(); n=0
    for k in range(-120,70):
        px=float(D.spot[b+k]); px=px if px>0 else float('nan')
        n+=pre(o,D.base+b+k+.05,px)
    later=D.spot[b+n:b+2700]; rows.append((d,n,float(D.spot[b-1]),float(D.spot[b+n])))
print('days with dropped first seconds:',[(d,n,p,q) for d,n,p,q in rows if n]); print('days with no pre-open price on tape:',sum(1 for r in rows if not r[2]>0))
# a real opening that stands still / comes back
o=types.SimpleNamespace(); pre(o,F.T0-1,25800.); print('real price equal to the pre-open one for 5 s then moves:',sum(pre(o,F.T0+k,25800. if k<5 else 25801.) for k in range(60)),'s dropped; back to it later:',pre(o,F.T0+30,25800.))
print('never moves for 70 s:',sum(pre(o2,F.T0+k,25800.) for o2 in [types.SimpleNamespace(_pre_px=25800.)] for k in range(70)))
# forward history after a restart with a 100 s hole
o=types.SimpleNamespace(fwd=25850.,_fwd_t=0,_fwd_guess=False,_spot_bad='',spot_id=0); E._reset_fwd(o)
o._fwd_fresh=lambda n:True; o._spot_age=lambda s:.1
for k in range(400):
    o.now_dt=dt.datetime.fromtimestamp(F.T0+k,config.IST); E._feed_fwd(o,F.T0+k,25800.,None)
h=o.fspot_hist; imp=o.impulse_f; print('forward history kept from second',h[0][0]-F.T0,'n',len(h))
E._reset_fwd(o); o.fspot_hist,o.impulse_f=h,imp       # what the warm start restores
for k in range(500,560):
    o.now_dt=dt.datetime.fromtimestamp(F.T0+k,config.IST); E._feed_fwd(o,F.T0+k,25800.,None)
print('after a 100 s hole + restart: history starts at second',o.fspot_hist[0][0]-F.T0,'(before the change it restarted at the hole)')
# "fill" for a book that is not a filler
for n in('apex_edge','spot_orb45','spot_dual','t28_fill'):
    b=paper.Book(n,config.VARIANTS[n],'2026-12-30'); b.ctl.update(dir=1)
    c=F._ctx(F.T0+3700,100.,.2); o1=c['by_key']['K']; o1.update(token='1',lot=65)
    try: paper.request_entry(b,c,o1,'t')
    except Exception as e: print(n,'ERR',repr(e)); continue
    pe=b.ctl.get('pending_entry'); print(n,'saved setup:',{k:v for k,v in (pe or {}).get('ctl',{}).items() if v is not None},'| filler book:',bool(b.p.get('fill') or b.p.get('retest_fill') or b.p.get('fill_tgt')))
print([n for n,p in config.VARIANTS.items() if any('fill' in k for k in p)])
