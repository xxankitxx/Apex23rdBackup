import sys, json, time
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
t0=time.time()
sc=K.evaluate(K.four_days()); print(K.line("four",sc)); print(time.time()-t0)
print(K.DAYS); print("LIVE",K.LIVE)
d=K.DAYS[0]; ts=K.trades(d); print(len(ts))
t=ts[0]; print({k:(v if not isinstance(v,(dict,list)) else type(v).__name__) for k,v in t.items()})
for dd in (K.DAYS[0],K.DAYS[20],K.DAYS[-1]):
    for t in K.trades(dd)[:2]+K.trades(dd)[-1:]:
        print(dd,t.get("book"),t.get("time_in"),"key",t.get("key"),"expiry",t.get("expiry"),"spot_in",t.get("spot_in"))
        print("   wt:",json.dumps(t.get("weather_trig"),default=str)[:1500])
# account trade fields
a=K.four_days()[d]; print({k:(v if not isinstance(v,(dict,list)) else type(v).__name__) for k,v in a[0].items()})
# expiry per day
import collections
for dd in K.DAYS:
    c=collections.Counter((t.get("expiry") or str(t.get("key"))[:30]) for t in K.trades(dd)); print(dd,K.KIND[dd],dict(c.most_common(3)), len(K.trades(dd)), min(t["_tr"] for t in K.trades(dd)))
