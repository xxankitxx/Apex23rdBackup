import sys; sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
import json
f = K.four_days()
sc = K.evaluate(f); print(K.line("four", sc))
d = K.LIVE[3]; print(d, K.KIND[d])
t = K.book_day(d, "ts_c20_9y")[0]; print({k: (v if k not in ("weather_trig","signal_trig","weather") else "...") for k, v in t.items()})
print(f[d][0])
d0 = K.DAYS[0]; t = K.book_day(d0, "ts_c20_9y"); print(d0, t and {k: (v if k not in ("weather_trig","signal_trig","weather") else "...") for k, v in t[0].items()})
t = K.book_day(d0, "noise_brk"); print(t and {k: (v if k not in ("weather_trig","signal_trig","weather") else "...") for k, v in t[0].items()})
for b in ["c20_9s","fade3x","p02_clock","t28_ts"]: print(b, b in K.BOOKS, sum(len(K.book_day(d,b)) for d in K.DAYS))
# field coverage
import collections
cov = collections.Counter(); n=0
for d in K.DAYS:
    for t in K.trades(d):
        n+=1
        for k in ("entry_bid","entry_ask","exit_bid","exit_ask","trigger_t","exit_fill_delay_s","key","entry_fill_delay_s"):
            if t.get(k) is not None: cov[k]+=1
print(n, cov)
import statistics
dl=[t["t_in"]-t["_tr"] for d in K.DAYS for t in K.trades(d)]
print("fill delay median", statistics.median(dl), max(dl), sum(x>5 for x in dl))
