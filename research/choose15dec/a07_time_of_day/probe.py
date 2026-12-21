import sys, time; sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
t0=time.time(); sc=K.evaluate(K.four_days()); print(K.line("four", sc), time.time()-t0)
print(sc["all36"], sc["live10"]); print(sc["first18"], sc["last18"])
print("H1",K.H1[0],K.H1[-1],"H2",K.H2[0],K.H2[-1],"LIVE",K.LIVE, {d:K.KIND[d] for d in K.DAYS})
d=K.DAYS[20]; ts=K.trades(d); print(len(ts)); t=ts[0]; print({k:(v if not isinstance(v,dict) else '...') for k,v in t.items()})
t0=time.time()
for _ in range(20): K.account(d, K.FOUR)
print("sim ms", (time.time()-t0)/20*1000)
a=K.four_days()[d]; print({k:(v if not isinstance(v,dict) else '...') for k,v in a[0].items()})
import collections
print(sum(len(K.trades(d)) for d in K.DAYS))
from datetime import datetime
from apex import config
print(datetime.fromtimestamp(t["_tr"], config.IST), t.get("time_in"))
# same-trigger ties among the four
n=0
for d in K.DAYS:
    c=collections.Counter(round(t["_tr"],1) for t in K.trades(d)); n+=sum(v>1 for v in c.values())
print("tie seconds", n)
import os; print(os.environ.get("APEX_RULE_TODAY"))
