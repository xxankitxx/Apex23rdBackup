"""Is the answer to 2 and 3 the same with the distances the engine itself saved at the trigger (112 of the 146 trades have them)? And a second,
separate way to the plain averages of 1 to 3 (no shared code but the trade list)."""
from m1_main import *
import copy
C=cohorts(); X=C['Both live books']; res=[result(r,False) for r in X]; base=[(q2(r),q3(r)) for r in X]; Y=[]; ch=0
for r in X:
    z=dict(r); a=dict(r['ahead']); d=r['d']
    if r['w_to_pdh'] is not None: a['prev high'],a['prev low'],a['prev close']=r['w_to_pdh']*d,r['w_to_pdl']*d,r['w_to_pdc']*d
    v=r['w_dist_hi'] if d>0 else r['w_dist_lo']
    if v is not None: a['day extreme']=v
    z['ahead']=a; Y.append(z)
new=[(q2(r),q3(r)) for r in Y]; print('answers that change: question 2',sum(a[0]!=b[0] for a,b in zip(base,new)),' question 3',sum(a[1]!=b[1] for a,b in zip(base,new)))
for q,f in ((2,q2),(3,q3)):
    o=between(Y,res,[f(r) for r in Y],lambda r:r['book']); print(q,o['yes'],o['no'],o['diff'],o['r95'],o['r6'],o['halves'])
print('--- second way to the averages'); import statistics as st
def net2(r):
    q,a,b=r['qty'],r['entry_ask'],r['exit_bid']; n=-(-q//(3510 if r['day']<'2026-11-02' else 1755)); buy=q*a; sell=q*b
    c=1.18*(20*n+buy*.0003563)+buy*.00003+1.18*(20*n+sell*.0003563)+sell*.0015; return (sell-buy-c)/buy*100
v=[net2(r) for r in X]; print('largest difference between the two ways',max(abs(a-b) for a,b in zip(v,res)))
for nm,f in (('1',lambda r:None if not r['sr_in'] else (bool(r['sr_in']['res']) and 100*(r['sr_in']['res'][0][0]/r['sr_in']['px']-1)<2.5)),):
    y=[x for x,r in zip(v,X) if f(r)]; n=[x for x,r in zip(v,X) if f(r) is False]; print(nm,len(y),round(st.mean(y),2),len(n),round(st.mean(n),2))
print('charges of buying and selling at once, in % of the price paid: middle',round(st.median([100*(fee(r['qty'],r['entry_ask']*r['qty'],True,r['day'])+fee(r['qty'],r['entry_bid']*r['qty'],False,r['day']))/(r['entry_ask']*r['qty']) for r in X]),2))
h=[((r['entry_ask']-r['entry_bid'])+(fee(r['qty'],r['entry_ask']*r['qty'],True,r['day'])+fee(r['qty'],r['entry_bid']*r['qty'],False,r['day']))/r['qty'])/abs(r['delta_in']) for r in X]; s=[(r['entry_ask']-r['entry_bid'])/abs(r['delta_in']) for r in X]
print('Nifty points needed to earn back: spread only, middle',round(st.median(s),2),'spread and charges, middle',round(st.median(h),2),'largest',round(max(h),1),'trades',len(h))
w=[((r['sr_in']['res'][0][0]-r['entry_ask'])*r['qty']-fee(r['qty'],r['entry_ask']*r['qty'],True,r['day'])-fee(r['qty'],r['sr_in']['res'][0][0]*r['qty'],False,r['day'])) for r in X if r['sr_in'] and r['sr_in']['res']]
print('sale exactly at the first resistance, after charges: trades',len(w),'would not pay',sum(x<=0 for x in w),'middle rupees',round(st.median(w)))
