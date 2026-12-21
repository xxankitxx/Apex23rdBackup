import sys, time; sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
t0=time.time()
sc=K.evaluate(K.four_days()); print(K.line("four",sc)); print(time.time()-t0)
print(len(K.BOOKS), K.BOOKS)
print(K.DAYS); print(K.LIVE)
tr=K.trades(K.DAYS[0]); print(len(tr)); u=tr[0]; print({k:(v if not isinstance(v,dict) else '...') for k,v in u.items()})
print(sum(len(K.trades(d)) for d in K.DAYS))
import collections
c=collections.Counter(u['book'] for d in K.DAYS for u in K.trades(d)); print(c.most_common())
print([ (u['_tr'],u['t_in'],u.get('trigger_t')) for u in tr[:5]])
print(set(u['rr'] for d in K.DAYS for u in K.trades(d)))
t0=time.time(); x=K.account(K.DAYS[0], K.FOUR+[b for b in K.BOOKS if b not in K.FOUR], admit=lambda trig,m,t,closed,books: K.live_rule(K.DAYS[0],m,t,closed,trig,extra=(m['book'],)) ); print(len(x), time.time()-t0)
print({k:(v if not isinstance(v,dict) else '...') for k,v in x[0].items()})
from apex.engine import conductor as cond
print(cond.REGIME_V4_FROM, cond.REGIME_FROM, cond.v4_books(K.DAYS[0]))
