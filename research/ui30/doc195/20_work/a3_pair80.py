from core import *
A=pickle.load(open(W+'a1.pkl','rb')); R={key(r):r for r in cohorts()['Account']}; from collections import Counter
N=[x for x in A if x['good'] and x['n60'] is not None and x['n60']<0]; print(Counter(R[x['key']]['src'] for x in N))
Y=[x for x in N if (R[x['key']]['src'] or R[x['key']]['book']) in ('apex_edge','spot_orb45')]; f=lambda X:(len(X),sum(x['net']>0 for x in X),round(sum(x['net']-x['n60'] for x in X)))
br=[x for x in Y if x['S'] and x['sc'] is not None and 0<x['sc']<=x['t60']]; nb=[x for x in Y if x['S'] and x not in br]; no=[x for x in Y if not x['S']]
print('pair trades among the 80: all, broken, not broken, no level (number, won, mark to sale)',f(Y),f(br),f(nb),f(no))
for d,h in (('2026-12-08','10:09:01'),('2026-12-15','09:47:06'),('2026-12-21','10:09:48'),('2026-12-24','09:28')):
    for x in A:
        if x['day']==d and x['time'].startswith(h): print(d,h,R[x['key']]['src'],R[x['key']]['book'],'one of the 80:',x in N,'mark',x['n60'],'paid',x['paid'],'qty',R[x['key']]['qty'])
