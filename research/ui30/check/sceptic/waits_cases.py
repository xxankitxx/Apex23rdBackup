# The engine's own "what is this book waiting for" (decision_commentary.pair_need, pair_waits) on random states. Reads code only, writes waits_cases.json here.
import os,sys,json,random,tempfile
from datetime import datetime,timedelta
from types import SimpleNamespace as NS
os.environ['APEX_PORT']='8851';os.environ['APEX_DATA']=tempfile.mkdtemp(prefix='sceptic_')
sys.path.insert(0,'D:/ApexOptions')
from apex import config
from apex.engine import decision_commentary as dc
random.seed(20261225);out=[]
for n in range(5000):
    expiry=n%6==0;day='2026-12-29' if expiry else '2026-12-24';now=datetime.fromisoformat(day+'T09:16:30').replace(tzinfo=config.IST)+timedelta(seconds=random.uniform(0,21600));t=now.timestamp()
    hi=round(random.uniform(25200,25700),1);rng=round(random.choice([random.uniform(15,59),random.uniform(60,190)]),1);lo=round(hi-rng,1);up=random.random()<.5
    ext_t=t-random.choice([random.uniform(0,40),random.uniform(30,1500)]);other=ext_t-random.uniform(30,1500);d=1 if up else -1;ext=hi if up else lo
    f=random.choice([random.uniform(-.02,.5),random.uniform(.4,.8),random.uniform(.5,1.1)]);sp=round(ext-d*f*rng,2);deep=random.choice([f,max(f,random.uniform(0,.85))]);pbx=round(ext-d*max(deep,f)*rng,2)
    if up:pbx=min(pbx,sp)
    else:pbx=max(pbx,sp)
    or_hi=round(sp+random.uniform(-10,120),1);or_lo=round(or_hi-random.uniform(40,200),1)
    if sp>or_hi and random.random()<.5:or_hi=round(sp+random.uniform(1,60),1)
    if sp<or_lo:or_lo=round(sp-random.uniform(1,60),1)
    done=random.choice([[],[],[1],[-1],[1,-1]]);resting=random.random()<.08;traded=random.random()<.1
    pb=dict(ok=True,hi=hi,lo=lo,rng=hi-lo,d=d,ext_t=ext_t,t_hi=ext_t if up else other,t_lo=other if up else ext_t,pbx=pbx,n=2000,span=2700)
    orday=t-datetime.fromisoformat(day+'T09:15:00').replace(tzinfo=config.IST).timestamp()>config.OR_WINDOW_S
    ctx=dict(now_dt=now,now_s=t,w0='2026-12-29',spot=sp,spot_age=.2,domino={},episode={},pb=pb,spot_hi=sp+12,spot_lo=sp-9,
             day=dict(or_hi=or_hi,or_lo=or_lo,or_done=orday,t0=datetime.fromisoformat(day+'T09:15:00').replace(tzinfo=config.IST).timestamp(),range_on=resting,range_since=t-600.,lo=lo,hi=hi))
    rows=[]
    for name in ('apex_edge','spot_orb45'):
        ctl={'pb_done':[d,round(ext_t,1)]} if name=='apex_edge' and traded else {'orb_done':list(done)} if name=='spot_orb45' else {}
        rows.append((name,)+tuple(dc.pair_need(name,NS(name=name,p=config.VARIANTS[name],pos=None,ctl=ctl,trades=[],capital=100000.,last_exit_s=None,blocked=''),ctx)))
    out.append(dict(day=day,t=t,spot=sp,pullback=dict(hi=hi,lo=lo,tHi=pb['t_hi'],tLo=pb['t_lo'],back=pbx,resting=resting,traded=traded),openingRange=dict(hi=or_hi,lo=or_lo,used=['CE' if x>0 else 'PE' for x in done]),said=[[r[0],r[1],r[2]] for r in rows],waits=dc.pair_waits(rows)))
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'waits_cases.json'),'w'));from collections import Counter
print(len(out),Counter((r[0],r[1]) for c in out for r in c['said']));print(Counter((w['src'],w['kind'],w['points'] is not None) for c in out for w in c['waits']))
