"""Uses the engine's own functions on made-up inputs. Nothing is written or started."""
import os,sys; os.environ['APEX_PORT']='9860'; sys.path.insert(0,'D:/ApexOptions')
from datetime import datetime
from apex import config; from apex.engine import paper
now=datetime(2026,12,23,11,0,0,tzinfo=config.IST); base=now.timestamp()
def ctx(t,sp,hi=25010.,lo=24950.,pb=None):
    from datetime import timedelta
    return dict(now_dt=now+timedelta(seconds=t),now_s=base+t,w0='2026-12-29',spot=sp,spot_hi=hi,spot_lo=lo,spot_age=.5,pb=pb or {'ok':False},day={},kill=False,blackout={},by_key={})
P={k:v for k,v in config.VARIANTS['t28_fill'].items()}
class Bk: pass
b=paper.Book('t28_fill',P,'2026-12-23')
b.day='2026-12-23'; g=[]
# 1. a filler signal fires, then a later check refuses it (the engine clears the listed keys only)
for t,s in((0,25011),(1,25017),(2,25011.5)): r=paper.evaluate_spot_breakout(b,ctx(t,s))
print('filler signal:',r[0],b.ctl.get('ep_type'),'fill =',b.ctl.get('fill'))
for k in("fire_id","ep_type","dir","leg","pb_trade","orb_trade","trig_str","trig_unit"): b.ctl.pop(k,None)
print('after a refusal, fill mark still there:',b.ctl.get('fill'))
# 2. a real pullback now fires with the old mark on it
v=dict(ok=True,rng=100.,d=1,hi=25100.,lo=25000.,t_hi=base-300,t_lo=base-1500,ext_t=base-300,pbx=25045.)
r=paper.evaluate_spot_breakout(b,ctx(60,25046.,hi=25100.,pb=v)); print('pullback signal:',r[0],b.ctl.get('ep_type'),'fill =',b.ctl.get('fill'),'-> would be sold by the filler rule')
# 3. a lapsed buy uses up the setup
q=paper.Book('spot_pb45',dict(config.VARIANTS['spot_pb45']),'2026-12-23'); r=paper.evaluate_spot_breakout(q,ctx(60,25046.,pb=v)); print('first look:',r[0]); 
q.ctl['pending_entry']={'t':base+60,'time':'','key':'NIFTY|OPT|2026-12-29|25000|CE','ctl':{},'d':1}; c=ctx(64,25046.,pb=v); print(paper.try_fill_entry(q,c)); print('one second later:',paper.evaluate_spot_breakout(q,ctx(65,25046.,pb=v)))
