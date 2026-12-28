"""Step 3: every count of my part of document 195 from paths.json, and a trade-by-trade comparison with 195G."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import json,csv,collections
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'
P=json.load(open(H+'paths.json')); C=collections.Counter
good=[r for r in P if r['ok']]; L=[r for r in good if r['out']<0]; W=[r for r in good if r['out']>0]
print('usable',len(good),'won',len(W),'lost',len(L),'| all: won',sum(r['out']>0 for r in P),'lost',sum(r['out']<0 for r in P),'sum',round(sum(r['out'] for r in P),2))
never=[r for r in L if r['best_net']<=0]; big=[r for r in L if r['hi']>=5]; mid=[r for r in L if r['best_net']>0 and r['hi']<5]
print('never green',len(never),'small',len(mid),'5 % or more',len(big),'10 % or more',sum(r['hi']>=10 for r in L),'sum of the three',len(never)+len(mid)+len(big),'overlap never&5%',sum(r['best_net']<=0 and r['hi']>=5 for r in L))
print('by month never',C(r['day'][5:7] for r in never),'>=5',C(r['day'][5:7] for r in big),'>=10',C(r['day'][5:7] for r in L if r['hi']>=10),'lost',C(r['day'][5:7] for r in L))
print('sized >=5 % among losses',sum(r.get('hi_sized',-99)>=5 for r in L),'sized >=10',sum(r.get('hi_sized',-99)>=10 for r in L),'positive sized mark seen',sum(r.get('best_sized',-1)>0 for r in L),'the rest',sum(not r.get('best_sized',-1)>0 for r in L))
rest=[r for r in L if not r.get('best_sized',-1)>0]
print('  the rest: never one sized second',sum(r['n_sized']==0 for r in rest),'; had sized seconds, all red',sum(r['n_sized']>0 for r in rest),'; green at top bid only',sum(r['best_net']>0 for r in rest))
print('money of losses: never',round(sum(r['out'] for r in never)),'small',round(sum(r['out'] for r in mid)),'5%+',round(sum(r['out'] for r in big)))
bl=[r for r in good if 'BE_LOCK' in (r['reason'] or '')]; allbl=[r for r in P if 'BE_LOCK' in (r['reason'] or '')]
print('BE_LOCK usable',len(bl),'lost',sum(r['out']<0 for r in bl),'of the lost, bid >=5 %',sum(r['out']<0 and r['hi']>=5 for r in bl),'| all',len(allbl),'lost',sum(r['out']<0 for r in allbl),'| lost by rule price',sum(r['rule_rs']<0 for r in bl),sum(r['rule_rs']<=0 for r in bl))
for r in bl: print('   ',r['day'],r['time_in'],r['time_out'],r['src'],r['key'][-8:],'paid',r['paid'],'sold',r['sold'],'rule %+.2f%%'%(100*(r['exit']/r['entry']-1)),'net',r['out'],'fees',r['fees'],'best bid %.1f%%'%r['hi'],'best sized',r.get('best_sized'),r['reason'][:60],r['efk'],r['efp'])
print('reasons, usable:');
for k,v in C((r['reason'] or '').split(' (')[0][:34] for r in good).most_common(40): print('   ',k,v,'lost',sum(r['out']<0 for r in good if (r['reason'] or '').split(' (')[0][:34]==k))
# compare with 195G
G={}
for x in csv.DictReader(open(R+'docs/195G_ACCOUNT_FILLS_25DEC.csv',encoding='utf-8-sig')): G[(x['session'],round(float(x['t_in']),3),x['key'])]=x
f=lambda s: float(s) if s not in('',None) else None
J=json.load(open(H+'acct.json')); T={}
for d,v in J.items():
    for n,t in enumerate(v['trades'],1): T[(d,n)]=t
bad=C()
for r in P:
    x=G.get((r['day'],round(float(T[(r['day'],r['n'])]['t_in']),3),r['key']))
    if x is None: bad['missing']+=1; continue
    if abs(f(x['outcome_rs'])-r['out'])>.011: bad['outcome']+=1; print('outcome differs',r['day'],r['n'],x['outcome_rs'],r['out'])
    if r.get('best_net') is not None and abs(f(x['best_net_rs'])-r['best_net'])>.6: bad['best_net']+=1
    if (x['reliable_subset']=='1')!=r['ok']: bad['ok']+=1
    if r.get('best_sized') is not None and abs((f(x['size_best_net']) or 0)-r['best_sized'])>.6: bad['best_sized']+=1
    if r.get('hi') is not None and abs(f(x['high_bid_pct'])-r['hi'])>.01: bad['hi']+=1
print('compared',len(P),'differences',dict(bad))
