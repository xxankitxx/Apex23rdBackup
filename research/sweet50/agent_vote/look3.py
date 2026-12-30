import sys; sys.path[:0]=['D:/ApexOptions/research/sweet50']; import bench
exec(open('D:/ApexOptions/research/sweet50/agent_vote/mech.py').read().split('# ---- mechanisms')[0])
LOG={}
def g(v,x):
    ok=v.net(x.rr)>=3
    if ok: LOG[(v.s.day,v.s.t)]=(sorted(v.lf(x.rr)),sorted(v.lf(opp(x.rr))),len(v.lv(x.rr)),len(v.lv(opp(x.rr))),v.crowd(x.rr))
    return ok
r=bench.run(panel((APEX,lambda v,x:v.crowd(x.rr)<=0,"own"),(ORB,None,"own"),(LEAD,g,"own")))
import numpy as np
for d,m in r.items():
    print(d,f"{100*(np.prod([1+x.r/100 for x in m])-1):+.0f}",' '.join(f"{x.i//60}-{x.o//60}:{'A' if x.book=='apex_edge' else 'O' if 'orb' in x.book else 'L'}{x.rr[0]}{x.r:+.0f}" for x in m))
    for x in m:
        if x.book==LEAD: print('     ',x.i//60,round(x.r),*LOG[(d,x.i)])
