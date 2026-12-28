"""Was the live Pullback book blind after the restart, and what would it have done with the outage filled in?
Same ImpulseWindow class; same zone test as paper.evaluate_pullback (range 60, 50-78 %, age 30 s, slack 2 %, before 14:45), no gates
beyond range mode. (a) as lived: seconds of the outage missing. (b) outage filled with the recovered spot. Question fixed first."""
import os,sys,pickle,time,datetime as dt
os.environ['APEX_PORT']='9560'; sys.path.insert(0,'D:/ApexOptions')
import pandas as pd
from apex.engine.impulse import ImpulseWindow
from apex.engine.daystate import DayState
spot,first,pr=pickle.load(open('spot.pkl','rb'))
d=pd.read_parquet('D:/ApexOptions/data/recovered/2026-12-24/ALL_gap_123328_125033.parquet',columns=['key','close','datetime']); d=d[d.key=='NIFTY|SPOT']
rec={int(dt.datetime.fromisoformat(x+'+05:30').timestamp()):float(c) for x,c in zip(d.datetime,d.close)}
hm=lambda t:dt.datetime.fromtimestamp(t).strftime('%H:%M:%S')
lived={t:v[0] for t,v in spot.items()}
def run(px,lab):
    w=ImpulseWindow(2700); D=DayState('2026-12-24'); last=None; done=set(); ok0=None; trg=[]; t0=min(px); rg=None
    for t in range(t0,1798102800):
        if t in px: last=(t,px[t])
        if last and t-last[0]<=5 and hm(t)>='09:15:00':
            w.add(t,last[1]); h=hm(t); D.add(t,last[1],int(h[:2])*60+int(h[3:5]))
        v=w.view(t)
        if v.get('ok')!=ok0: print(lab,hm(t),'window usable:',v.get('ok'),'n/span',v.get('n'),v.get('span')); ok0=v.get('ok')
        if D.range_on!=rg: print(lab,hm(t),'range mode',D.range_on); rg=D.range_on
        if not v.get('ok') or not v['d'] or v['pbx'] is None or v['rng']<60 or t-v['ext_t']<30 or D.range_on: continue
        o,e=(v['lo'],v['hi']) if v['d']>0 else (v['hi'],v['lo']); f=(e-last[1])*v['d']/v['rng']; fm=(e-v['pbx'])*v['d']/v['rng']
        k=(v['d'],v['ext_t'])
        if fm<=.80 and .5<=f<=.78 and k not in done: done.add(k); trg.append((hm(t),'CE' if v['d']>0 else 'PE',o,e,round(f,2)))
    print(lab,'setups',trg); print(lab,'day hi/lo',D.hi,hm(D.t_hi),D.lo,hm(D.t_lo),'OR',D.or_hi,D.or_lo)
run(lived,'LIVED '); run({**lived,**rec},'FILLED')
B=1798096833.0
x=sorted((v-B,k) for k,v in first.items()); print('first packet after 12:50:33.0: spot etc',x[:4]); 
o=[(round(s,2),k) for s,k in x if '2026-12-29|25' in k or '2026-12-29|24' in k]; print(len(o),o[:3],o[-6:])
for k in('NIFTY|FUT','NIFTY|OPT|2026-12-29|25350|CE','NIFTY|OPT|2026-12-29|25400|CE','NIFTY|OPT|2026-12-29|25400|PE'): print(k,round(first[k]-B,2))
print('exchange day high/low in the first index packet after the restart',spot[min(t for t in spot if t>=1798096833)])
