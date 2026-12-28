# 90 random trades of the two live books, 100 publications each, through the ENGINE's own Voice._hold: how far each exit is, which is nearest, NEAR or not.
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import sys,json,random,math
from datetime import datetime,timedelta,timezone
sys.path.insert(0,'D:/ApexOptions')
from apex import config
from apex.engine import voice as V
Z=timezone(timedelta(hours=5.5));random.seed(4114)
for b in ('apex_edge','spot_orb45'):
    v=config.VARIANTS[b];print(b,{k:v.get(k) for k in ('prem_tgt','prem_stop','prem_hard_stop','lock_pct','lock_trail_pct','pb_flatten','max_hold_s','dte0_max_hold_s','orb_gap','spot_trail')})
out=[]
for n in range(90):
    src=random.choice(('apex_edge','spot_orb45'));p=config.VARIANTS[src];rr=random.choice(('CE','PE'));d=1 if rr=='CE' else -1;exp=random.random()<.35
    day=datetime(2026,12,29 if exp else 24,random.randint(9,14),random.randint(20,50),0,tzinfo=Z);t0=day.timestamp();e=round(random.uniform(20,260)/.05)*.05;e=round(e,2);spot=25400.;delta=round(d*random.uniform(.2,.95),3) if random.random()<.85 else None
    orb=src=='spot_orb45';stop=spot-d*random.uniform(8,90);tgt=spot+d*random.uniform(15,120)
    pos=dict(key=f'NIFTY|OPT|2026-12-29|25400|{rr}',strike=25400,rr=rr,dir=d,expiry='2026-12-29',entry=e,t_in=t0,src=src,exit_plan='source',qty=650,lots=10,true_fill=True,fill_entry=round(e+.3,2),buy_fee=60.,spot_in=spot)
    if orb:pos.update(orb=dict(stop=stop),target_spot=tgt if random.random()<.8 else None,stop_spot=stop)
    v=V.Voice();px=e;t=t0;best=e;steps=[]
    for k in range(100):
        t+=random.choice((1,1,1,2,5,9)) if random.random()<.97 else 40
        px=max(.05,round((px*(1+random.gauss(0,.012)))/.05)*.05);px=round(px,2);spot+=random.gauss(0,2.5);best=max(best,px)
        if orb and (pos.get('lock_armed') or px>=e*(1+p['lock_pct']/100)):pos.update(lock_armed=True,lock_floor=round(best*(1-p['lock_trail_pct']/100),2))
        ctx=dict(by_key={pos['key']:dict(bid=round(px-.1,2) or .05,ask=round(px+.1,2),ltp=px,age=.5,delta=delta)},spot=spot,now_dt=datetime.fromtimestamp(t,Z),now_s=t)
        h=v._hold(ctx,pos,t)
        steps.append(dict(t=t,px=px,spot=spot,lock=pos.get('lock_floor') if pos.get('lock_armed') else None,level=h['level'],nearest=h['nearest'],exits=[{q:x.get(q) for q in ('kind','px','away_px','away_spot','left_s','at')} for x in h['exits']]))
    out.append(dict(pos=dict(pos,premium_target_pct=p.get('prem_tgt'),premium_stop_pct=p.get('prem_stop'),hard_stop_pct=None if p.get('prem_tgt') else p.get('prem_hard_stop'),on_spot=orb,max_hold_s=p.get('max_hold_s') or None),day=day.strftime('%Y-%m-%d'),delta=delta,steps=steps))
json.dump(out,open('hold_cases.json','w'));print(len(out),'trades',sum(len(x['steps']) for x in out),'publications')
