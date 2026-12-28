from core import *
from collections import Counter
for nm,X in cohorts().items():
    print(nm,len(X),'| Q1 yes/no/unknown',Counter(q1(r) for r in X),'| Q2',Counter(q2(r) for r in X),'| Q3',Counter(q3(r) for r in X),'parts option, Nifty, OI wall',[sum(q3parts(r)[i] for r in X) for i in range(3)])
    print('    days with yes: Q1',len({r['day'] for r in X if q1(r)}),'Q2',len({r['day'] for r in X if q2(r)}),'Q3',len({r['day'] for r in X if q3(r)}))
print(Counter((r['src'],r['ep_type']) for r in cohorts()['Account']).most_common(40))
