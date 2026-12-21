import sys, time; sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
t0=time.time()
sc=K.evaluate(K.four_days()); print(K.line("four",sc), time.time()-t0)
d=K.DAYS[0]; ts=K.trades(d); print(len(ts)); print(ts[0]); print(K.DAYS, K.LIVE); print(len(K.BOOKS), K.BOOKS)
print({dd:len(K.trades(dd)) for dd in K.DAYS})
import collections
print(collections.Counter(t.get("reason") for dd in K.DAYS for t in K.trades(dd)).most_common(12))
