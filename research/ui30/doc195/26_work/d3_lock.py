"""Agent 26 on agent 04, sections 4 and 5: lock sales in every book, and floors since 23 December."""
from c import *
import re,collections,statistics as st
L=[]
for f in sorted(glob.glob(W+'led_*.pkl.gz')): L+=pickle.load(gzip.open(f))
print(len(L)); K=[r for r in L if str(r.get('reason') or '').startswith('LOCK (') and 'armed +18' in r['reason']]
S={}
for r in K: S.setdefault((r['day'],r['key'],r['time_in'],round(r['entry'],2),round(r['exit'],2)),[]).append(r)
print('+18 % lock sales',len(K),'different',len(S),'days',len({k[0] for k in S})); lost=[]; under=0; res=[]
for k,v in S.items():
    r=v[0]; q=int(r['qty']); m=re.search(r'from best ([\d.]+)',r['reason']); best=float(m.group(1)); fl=best*.9; under+=r['exit']<fl-.005
    tf=[x for x in v if x.get('true_fill') and x.get('net_rs') is not None]
    if tf: x=tf[0]; p=100*x['net_rs']/(x['fill_entry']*x['qty'])
    else:
        a=r.get('entry_ask') or r['entry']; b=r.get('exit_bid') or r['exit']; p=100*((b-a)*q-fee(a*q,q,True,r['day'])-fee(b*q,q,False,r['day']))/(a*q)
    res.append(p)
    if p<=0: lost.append((k,round(p,2),[x['book'] for x in v][:4],r['reason'][:70]))
print('print under the floor',under,'| after spread and charges: lost',len(lost),lost,'| lowest five',sorted(np.round(res,2))[:5],'middle',round(st.median(res),2))
o=[r for r in K if r['book']=='spot_orb45']; print('Opening range itself',len(o),[(r['day'],r['time_in']) for r in o])
c=[r for r in K if r['book']=='conductor' or r.get('src')=='x']; print('account rows',len(c))
# the live pair, by best price reached (book price) : the open zone
T=load(); P=[t for t in T if t.pair]
for nm,bk,top in (('Pullback','apex_edge',20),('Opening range','spot_orb45',18)):
    X=[t for t in P if t.book==bk]
    def pk(t):
        r=t.r; b=r.get('best_prem') or 0; return 100*(max(b,r['entry']+(r.get('peak_pts') or 0))/r['entry']-1)
    def after(t):
        r=t.r; a=r.get('entry_ask') or r['entry']; b=r.get('exit_bid') or r['exit']; return 100*((b-a)*t.q-fee(a*t.q,t.q,True,t.day)-fee(b*t.q,t.q,False,t.day))/(a*t.q)
    Z=[t for t in X if 5<=pk(t)<top]; H=[t for t in X if pk(t)>=top]; lo=[t for t in X if pk(t)<5]
    f=lambda Y:(len(Y),'lost',sum(after(t)<=0 for t in Y),'average',round(np.mean([after(t) for t in Y]),2)) if Y else 0
    print(nm,'best +5 to +%d %%'%top,f(Z),'| at or above',f(H),'| under +5',f(lo))
    print('   reasons',collections.Counter(re.sub(r'[\d.,+-]+','#',str(t.r['reason']))[:26] for t in X).most_common(8))
    tg=[after(t) for t in X if str(t.r['reason']).startswith('TARGET')]; bk_=[after(t) for t in X if str(t.r['reason']).startswith('BOOK')]; lk=[after(t) for t in X if str(t.r['reason']).startswith('LOCK')]
    for n,y in (('TARGET',tg),('BOOK',bk_),('LOCK',lk)):
        if y: print('   ',n,len(y),'lost',sum(v<=0 for v in y),'range',np.round([min(y),np.median(y),max(y)],1))
