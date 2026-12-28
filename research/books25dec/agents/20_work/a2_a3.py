import env
import test_faults_25dec as F
from apex.engine import paper, conductor as C
from apex import config
import types
T0=F.T0
def run(b,seq):
    for t,px,sa,oa in seq:
        r=paper.check_exit(b,F._ctx(T0+3700+t,px,sa,opt_age=oa))
        if r: return t,r['reason'],r['exit'],r.get('stale_exit')
    return None
for n in('apex_edge','spot_orb45'):
    print(n,'dead option quote at 88 for 60 s, index dead:',run(F._held(n),[(k*.5,88.,9e9,30.) for k in range(120)]))
    print(n,'quote alive then silent right after the stop:',run(F._held(n),[(0,88.,9e9,.1)]+[(k*.5,88.,9e9,k*.5+.1) for k in range(1,60)]))
    print(n,'one print at 88 then back to 97, index dead:',run(F._held(n),[(0,88.,9e9,.1)]+[(k*.5,97.,9e9,.1) for k in range(1,60)]))
    print(n,'   the same, index healthy:',run(F._held(n),[(0,88.,.2,.1)]+[(k*.5,97.,.2,.1) for k in range(1,60)]))
# a spot-decided exit waiting on a dead index, then a premium stop: which reason is saved?
b=F._held('apex_edge'); c=F._ctx(T0+3700,99.,.2); c['spot']=24890.; c['spot_age']=.2; c['by_key']['K']['age']=.1
print('spot stop trigger ->',paper.check_exit(b,c),b.pos.get('pending'),'(apex_edge: premium exit replaces the index stop)')
b=F._held('spot_orb45'); c=F._ctx(T0+3700,99.,.2); c['spot']=24890.; paper.check_exit(b,c); print('orb pending:',b.pos.get('pending'))
print('orb: index then dies, option holds at 99 for 60 s:',run(b,[(1+k*.5,99.,9e9,.1) for k in range(120)]))
b=F._held('spot_orb45'); c=F._ctx(T0+3700,99.,.2); c['spot']=24890.; paper.check_exit(b,c)
print('orb: index dies, premium 88:',run(b,[(1+k*.5,88.,9e9,.1) for k in range(20)]))
print('--- a3')
def acct(seq,name='apex_edge',ask=None):
    acc,step=F._account(100.,name)
    for t,px in seq:
        if px is None: continue
        r=step(T0+4000+t,px)
        if r: return t,r[1]['exit'],r[1]['reason'][:25]
    return None
print('steps every 0.5 s:',acct([(k*.5,97.) for k in range(400)]))
for gap in(4.,5.,5.5,7.): print('steps every',gap,'s for 5 min:',acct([(k*gap,97.) for k in range(int(300/gap))]))
print('prices missing 1 s in every 4 s:',acct([(k*4+j*.5,97.) for k in range(60) for j in (0,1)]))
print('flat target +25 % during the wait:',acct([(k*.5,125.) for k in range(400)]))
# stop reading: the account compares the BID, the book the last price
print('last price 90.4 (book holds), bid 89.9:',acct([(0,89.9)]))
