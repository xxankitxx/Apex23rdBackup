"""Small direct checks of the recovery path with the real functions, on made-up books. Writes nothing."""
import os,sys,datetime as dt
os.environ['APEX_PORT']='9560'; sys.path.insert(0,'D:/ApexOptions')
from apex import config
from apex.engine import paper
from apex.engine.daystate import DayState
T=1798096833.3; now=dt.datetime.fromtimestamp(T,config.IST)
def ctx(o,on=True,ok=False,t=T): return dict(now_s=t,now_dt=dt.datetime.fromtimestamp(t,config.IST),fut=25308.85,fut_mid=None,spot=25308.85,spot_age=.1,fut_age=None,blackout=dict(on=on,exits_ok=ok),by_key={o['key']:o},by_id={},domino=dict(z=0),options=[o],day={},book_state={})
K='NIFTY|OPT|2026-12-29|25350|CE'
def o(ltp,age): return dict(id=1,key=K,ltp=ltp,bid=ltp,ask=ltp,age=age,ltt=None,strike=25350.,rr='CE',expiry='2026-12-29',delta=.5)
def bk(name,tin,last,**kw):
    b=paper.Book(name,config.VARIANTS[name],'2026-12-24'); b.pos=dict(key=K,id=1,strike=25350.,rr='CE',expiry='2026-12-29',lots=10,qty=650,entry=130.,t_in=tin,dir=1,fut_in=25370.,best=25370.,trail=False,spot_in=25315.,last=last,**kw); return b
print('A: clock ran out during the outage, option not quoted yet on the first step (last seen price 131.35, 17 min old)')
b=bk('apex_edge',T-1900,131.35,pb=dict(origin=25200.,ext_px=25400.,rng=100.))
try:
    t=paper.check_exit(b,ctx(o(None,9e9))); print('  closed:',t and {k:t.get(k) for k in('exit','reason','stale_exit','exit_quote_age')})
except Exception as e: print('  raised',type(e).__name__,e)
print('B: gain trail average after a restart: first single print')
c=bk('t28_fill',T-900,140.,gt_peak=7.8,gt_peak_raw=7.8,earned_floor_pct=.5,earned_floor_kind='EARLY_CUSHION',earned_floor_peak=7.8)
print('  ',paper._hard_stop_gain_trail(c,ctx(o(130.5,.1),False,True),c.pos,130.5,o(130.5,.1)))
print('C: gap memory of a gap-guarded book (t28_gap) after a restart'); g=paper.Book('t28_gap',config.VARIANTS['t28_gap'],'2026-12-24')
for s in range(0,30): paper._track_gap(g,ctx(o(130.,.1),on=s<21,t=T+s))
print('   gap_last =',g.ctl.get('gap_last'),'(needs',g.p['pb_gap_block_s'],'s; the real hole was 1026 s)')
print('D: day state when the warm file is over',config.WARM_MAX_AGE_S,'s old: a new one starting 13:10'); D=DayState('2026-12-24'); t=1798098000
for s in range(4000): D.add(t+s,25300.,790)
print('   or_late',D.or_late,'or_hi',D.or_hi,'or_done',D.or_done(t+3999),'day hi/lo',D.hi,D.lo)
