import sys, time; sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
t0=time.time()
sc=K.evaluate(K.four_days()); print(K.line("four",sc), round(time.time()-t0,1))
B=K.BOOKS
L=[b for b in B if "c20_9" in b]; O=[b for b in B if b.startswith("spot_orb")]; P=[b for b in B if b=="apex_edge" or b.startswith("edge_")]; N=[b for b in B if "noise_brk" in b]
import collections
for nm,g in (("L",L),("O",O),("P",P),("N",N)):
    print(nm,len(g))
    for b in g:
        n=sum(len(K.book_day(d,b)) for d in K.DAYS); nd=sum(1 for d in K.DAYS if K.book_day(d,b)); nl=sum(len(K.book_day(d,b)) for d in K.LIVE)
        print("  ",b,n,"trades on",nd,"days; live trades",nl)
print([b for b in B if "orb" in b or "edge" in b or "noise" in b])
t=K.book_day(K.DAYS[0],"ts_c20_9y")
if t: print({k:(v if not isinstance(v,dict) else "{..}") for k,v in t[0].items()})
from apex.engine import conductor as cond
import datetime
for d in K.DAYS:
    ex=set()
    for b in K.FOUR:
        for t in K.book_day(d,b): ex.add(cond._expiry_of(t))
    print(d, datetime.date.fromisoformat(d).strftime("%a"), K.KIND[d], sorted(ex), "EXP" if d in ex else "")
print(cond.REGIME_V4_FROM, cond.REGIME_NOISE_FROM, cond.VETO_OFF_FROM, cond.SAME_SIDE_FROM, cond.RULE_TODAY)
t1=time.time()
for d in K.DAYS: K.account(d, ["c20_9s","spot_orb45","apex_edge","noise_brk"], admit=lambda trig,m,t,closed,books,d=d: K.live_rule(d,m,t,closed,trig,lead="c20_9s"))
print("36 day sims", round(time.time()-t1,2))
