import env,time,json,datetime as dt
import test_faults_25dec as F, test_c15_council as C
from apex.engine import council,paper,daystate,pred
from apex import config
class S:                                             # core trail: 25 points from the best, best cleared at a sale (c20_08._exit)
    def __init__(s): s.best=None; s.last_exit=-10**9; s.sells=[]
    def on_second(s,i,D,pos):
        f=float(D.fwd[i])
        if pos is None: return None
        s.best=f if s.best is None else max(s.best,f)
        if s.best-f>=25: s.best=None; s.last_exit=i; s.sells.append(i); return ('SELL','FWD_TRAIL')
def runner(keep_best):
    council._DAYS.clear(); eng=C._Eng(); a=council.Adapter('c20_9y',C.DAY,C.W0); a.strat=C._Script(10,10**9)
    b=paper.Book('fr_c20_9y',config.VARIANTS['fr_c20_9y'],C.DAY)
    for s in range(8,13): c=C._ctx(s,ltp=150.,age=.2); eng._fwd_t=c['now_s']; a.step(eng,b,c)
    a.strat=S(); old=council.Adapter._keep_best
    if not keep_best: a._keep_best=lambda spos:None
    # forecast says hold for 60 s, then no longer
    pred.held_keep=lambda ctx,pos,bid: ctx['now_s']<C.T0.timestamp()+80
    for s in range(13,400):
        eng.fwd=25100. if s<20 else 25070.              # 30 back from the best, then flat
        c=C._ctx(s,ltp=170.,age=.2); eng._fwd_t=c['now_s']; a.step(eng,b,c)
        if b.trades: return 'sold at second',s,'sale asked',len(a.strat.sells),'times'
    return 'still held at 400','sale asked',len(a.strat.sells),'times'
print('fr_c20_9y runner, before the change:',runner(False)); print('fr_c20_9y runner, stage:            ',runner(True))
# release cost
o=F._eng(); from apex.engine import weather,impulse
o.impulse=impulse.ImpulseWindow(2700); o.day_state=daystate.DayState('2026-12-30')
import apex.engine_main as EM; from collections import deque
o._spot_held=deque((F.T0+k,25800.+k%7,105.) for k in range(300)); o._basis_ref=105.; t=time.perf_counter(); EM.Engine._release_spot(o,F.T0+299); print('releasing 300 held seconds: %.1f ms, added %d'%(1e3*(time.perf_counter()-t),len(o.spot_hist)))
# flicker round the limit: spread wobbles 98-102 for the first minute
o=F._eng(); sp=lambda k:25700.+k if k<30 else 25800.; F._run(o,200,sp,lambda k:sp(k)+(98 if k%6==5 else 102))
print('spread wobbling 98-102: seconds kept %d of 200, low %s (true 25700)'%(len(o.spot_hist),min(p for _,p in o.spot_hist)))
# a day state saved before the change, reloaded the same day
d=daystate.DayState('2026-12-24'); d.add(1.,25700.,600); d.add(2.,25500.,601); st={k:v for k,v in d.dump().items() if not k.startswith('cash')}
d2=daystate.DayState.load(st); d2.add(3.,25600.,700); print('old saved state + restart: high/low for tomorrow',d2.cash_hi,d2.cash_lo,'true 25700 25500')
# smooth calibrator and cost
import numpy as np; from apex.predict.models import Calibrator
c=Calibrator(); rng=np.random.default_rng(1); p=rng.uniform(.0,1,8000); c.update(p,rng.uniform(size=8000)<p*.6+.05)
for f in('one','smooth'):
    t=time.perf_counter(); [getattr(c,f)(.4) for _ in range(5000)]; print(f,'%.1f us'%((time.perf_counter()-t)/5000*1e6))
x=np.linspace(0,1,501); y=[c.smooth(v) for v in x]; print('smooth range',min(y),max(y))
