from c import *
L=[]
for f in sorted(glob.glob(W+'led_2026-12-1*.pkl.gz')): L+=pickle.load(gzip.open(f))
for r in L:
    if r['day']=='2026-12-22' and r['time_in'][:5] in('14:20',) and str(r.get('reason')).startswith('LOCK'):
        print({k:r.get(k) for k in('book','row','src','time_in','time_out','qty','entry','exit','entry_bid','entry_ask','exit_bid','exit_ask','pnl_rs','net_rs','true_fill','trigger_ltp','best_prem','peak_pts')},r['reason'])
A=[t for t in load() if t.acct and str(t.r['reason']).startswith('LOCK (') and 'armed +18' in t.r['reason']]
print('account lock sales',len(A))
for t in A:
    r=t.r; a=r.get('entry_ask') or r['entry']; b=r.get('exit_bid') or r['exit']; q=t.q
    print(t.day,r['time_in'],t.book,r.get('src'),'paid',t.paid,'sold',t.sold,'net %',round(100*t.net/t.V,2),'| at offer and bid %',round(100*((b-a)*q-fee(a*q,q,True,t.day)-fee(b*q,q,False,t.day))/(a*q),2),'ask',a,'bid',b)
