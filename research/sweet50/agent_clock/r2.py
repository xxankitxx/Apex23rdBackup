from lib import *
import numpy as np
m=b.mechs(HERE+"/mech.py"); P=thin({"apex_edge","spot_orb45","c20_9y","t28_tt8"}); g={x["name"]:x["make"] for x in m}
R=b.run(g["three shifts"]); R2=b.run(b.pair)
for i,d in enumerate(P["days"]):
    f=P["data"][d]["facts"]; D=lambda m:100*(np.prod([1+x.r/100 for x in m])-1)
    print(i,"EXP" if f["expiry"] else "eve" if f["eve"] else "   ",f["weekday"],f["gap"],"pair%+.0f shifts%+.0f"%(D(R2[d]),D(R[d])),[f"{x.book[0]}{x.i//60}-{x.o//60}:{x.r:+.0f}" for x in R[d]])
S=[("shifts %s"%(k,),(lambda k:lambda:g["three shifts"](*k))(k)) for k in [(15,30,120,285),(15,30,135,285),(15,30,165,285),(15,30,150,240),(15,30,150,300),(10,30,150,285),(15,40,150,285),(99,99,150,285),(15,30,999,999),(5,30,150,285)]]
S+=[("decay %s"%k,(lambda k:lambda:g["decay faster than the clock"](k))(k)) for k in (.03,.045,.08)]
S+=[("gapsize %s"%k,(lambda k:lambda:g["small gap Leader, big gap pair"](k))(k)) for k in (50,100,130)]
S+=[("gapfill %s"%k,(lambda k:lambda:g["gap filled first"](k))(k)) for k in (0,75,100)]
S+=[("exp pm %s"%k,(lambda k:lambda:g["expiry afternoon silent"](k))(k)) for k in (90,210,285)]
show(S)
