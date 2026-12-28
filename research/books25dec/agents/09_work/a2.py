import json,numpy as np,collections
R=json.load(open('a1.json')); X=[r for r in R if r['book']=='spot_orb45']
def kind(w): return 'BOOK' if w.startswith('BOOK') else 'LOCK' if w.startswith('LOCK') else 'RANGE' if 'opening range' in w else 'STOP' if w.startswith('STOP') else 'TIME'
print('as traded');
for k in('BOOK','LOCK','STOP','RANGE','TIME'):
    x=[r for r in X if kind(r['why'])==k]
    if x: print(k,len(x),'mean ret %.1f'%np.mean([r['ret'] for r in x]),'best %.1f'%np.mean([r['pk'] for r in x]),'kept median %.0f%%'%np.median([100*r['ret']/max(r['pk'],.1) for r in x]),'hold med',round(np.median([r['hold'] for r in x])),'after sale best +%.0f med over exit'%np.median([r['ab']-r['ret'] for r in x]),'went on 10+ pts more',sum(r['ab']-r['ret']>=10 for r in x),'15:00 vs exit med %.0f'%np.median([r['ae']-r['ret'] for r in x]))
b=[r for r in X if kind(r['why'])=='BOOK']
for lo,hi in((15,25),(25,40),(40,70),(70,200)):
    x=[r for r in X if r['lv'] and lo<=r['lv']<hi]; h=[r for r in x if kind(r['why'])=='BOOK']
    print('level',lo,hi,'n',len(x),'hit',len(h),'mean ret at hit %.1f'%np.mean([r['ret'] for r in h]) if h else '','all mean %.1f'%np.mean([r['ret'] for r in x]))
print('labels',collections.Counter(r['lvn'] for r in X))
for q in(0,1,2):
    x=[r for r in X if r['q'][q]>=0]; print('+',(5,10,18)[q],len(x),'lost',sum(r['ret']<=0.51 for r in x),'sum of losers %.0f'%sum(r['ret'] for r in x if r['ret']<=.51),'handback mean %.1f'%np.mean([r['pk']-r['ret'] for r in x]))
print('give back mean all %.1f'%np.mean([r['pk']-r['ret'] for r in X]), 'mean best %.1f mean ret %.2f'%(np.mean([r['pk'] for r in X]),np.mean([r['ret'] for r in X])))
ks={(r['day'],r['tm'],r['key']) for r in X}
for bk in('spot_orb45_r002','spot_orb45_r003','spot_orb45_r005'):
    y=[r for r in R if r['book']==bk]; n=[r for r in y if (r['day'],r['tm'],r['key']) not in ks]; print(bk,len(y),'not in base',[(r['day'],r['tm'],round(r['ret'],1),round(r['pk'],1),r['why'][:30]) for r in n],'was+5 lost',sum(r['pk']>=5 and r['ret']<=.51 for r in y),'of',sum(r['pk']>=5 for r in y))
