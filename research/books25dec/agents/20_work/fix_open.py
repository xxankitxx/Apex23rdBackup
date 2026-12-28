import env,datetime as dt,types
from collections import deque
import test_faults_25dec as F, apex.engine_main as EM
from apex import config
E=EM.Engine
def run(sp,fu,n=200):
    o=F._eng(); o._spot_held=deque(maxlen=300)
    for k in range(n):
        t=F.T0+k; o.now_s,o.now_dt=t,dt.datetime.fromtimestamp(t,config.IST); E._spot_guard(o,t,sp(k),fu(k),None)
        if o._spot_bad: E._hold_spot(o,t,sp(k),fu(k),.2); continue
        learned=len(o._basis_hist)>=60 or o._basis_ref!=config.SPOT_BASIS_REF
        if o._spot_held and not learned and t-o._spot_held[0][0]<300: o._spot_held.append((t,sp(k),fu(k)-sp(k))); continue
        E._release_spot(o,t); E._add_spot(o,t,sp(k))
    ts=[t for t,_ in o.spot_hist]; return len(ts),min(p for _,p in o.spot_hist),ts==sorted(set(ts))
sp=lambda k:25700.+k if k<30 else 25800.
print('wobble 98-102, repaired:',run(sp,lambda k:sp(k)+(98 if k%6==5 else 102)))
print('steady 105:',run(sp,lambda k:sp(k)+105)); print('normal 20:',run(sp,lambda k:sp(k)+20))
w=lambda k:25300. if k==10 else sp(k); print('wild print at 10 s stays out:',run(w,lambda k:sp(k)+(98 if k%6==5 else 102)))
