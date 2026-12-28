from core import *
from collections import defaultdict,Counter
A=load(lambda m:m['acct']); S=[t for t in A if t.screen]
def diff(x,B=20000,seed=11):
    """x: (day, group 0/1, value) -> mean(group1)-mean(group0) with the 95 % range, whole days drawn"""
    k=sorted({d for d,_,_ in x}); ix={d:i for i,d in enumerate(k)}; s=np.zeros((2,len(k)));n=np.zeros((2,len(k)))
    for d,g,v in x: s[g,ix[d]]+=v; n[g,ix[d]]+=1
    r=np.random.default_rng(seed).integers(0,len(k),(B,len(k))); m=[s[g][r].sum(1)/np.maximum(n[g][r].sum(1),1) for g in(0,1)]; z=m[1]-m[0]
    return round(s[1].sum()/n[1].sum()-s[0].sum()/n[0].sum(),1),np.percentile(z,[2.5,97.5]).round(1),int(n[1].sum()),int(n[0].sum())
W=lambda t:100.*(t.net>0)
print('won: first mark red minus not red (points)',diff([(t.day,int(t.mark[0]<0),W(t)) for t in S]))
F=[(t,t.mark[t.full][0]) for t in S if t.full.any() and t.t[t.full][0]<=5]
print('won: first FULL-QUANTITY mark red minus not',diff([(t.day,int(v<0),W(t)) for t,v in F]),'; same 194 trades, first top-bid mark',diff([(t.day,int(t.mark[0]<0),W(t)) for t,v in F]))
print('winners red %.1f%% losers red %.1f%% on full quantity'%(100*51/72,100*103/122))
for full in(False,True):
    x=[(t,at(t,60,full)) for t in S]; x=[(t,v) for t,v in x if v is not None]; print('at 60 s','full' if full else 'top','won red minus not',diff([(t.day,int(v<0),W(t)) for t,v in x]),'change after the mark, % of paid, red minus not',diff([(t.day,int(v<0),100*(t.net-v)/t.cost) for t,v in x]))
X=[(t,at(t,60,True)) for t in S]; X=[(t,v) for t,v in X if v is not None and v<0]
for nm,f in (('every full-quantity mark red up to 60 s',lambda t:(t.mark[(t.t<=60)&t.full]<0).all()),('every top-bid mark red up to 60 s',lambda t:(t.mark[t.t<=60]<0).all()),('every top-bid mark red from 30 to 60 s',lambda t:(t.mark[(t.t<=60)&(t.t>=30)]<0).all())):
    a=[(t,v) for t,v in X if f(t)]; b=[(t,v) for t,v in X if not f(t)]; print(nm,': won',sum(t.net>0 for t,_ in a),'of',len(a),'| the others',sum(t.net>0 for t,_ in b),'of',len(b))
sr=Counter(); wn=Counter(); rs=Counter()
for t,v in X:
    k=t.m['src'] or t.book; sr[k]+=1; wn[k]+=t.net>0; rs[k]+=t.net-v
print('the 80 by the book that gave the signal:',[(k,f'{wn[k]} of {n} won',round(rs[k])) for k,n in sr.most_common()])
P=[(t,v) for t,v in X if (t.m['src'] or t.book).startswith(('apex_edge','spot_orb45'))]; print('from the live pair',len(P),'won',sum(t.net>0 for t,_ in P),'sum',round(sum(t.net-v for t,v in P)),'without them',len(X)-len(P),'won',sum(t.net>0 for t,_ in X)-sum(t.net>0 for t,_ in P))
print('by month',{m:(sum(t.net>0 for t,_ in X if t.day[5:7]==m),sum(1 for t,_ in X if t.day[5:7]==m),round(sum(t.net-v for t,v in X if t.day[5:7]==m))) for m in('10','11','12')})
# what the first red mark is made of (all 334, % of price paid)
fee=[];spr=[];mov=[]
for t in S:
    i=t.j[0]; b=t.bid[i]; a=t.ask[i]; mid=(a+b)/2; f=100*(t.buyfee+leg(b,t.q,t.day,False))/t.cost; fee.append(-f); spr.append(-100*(a-b)/2/t.paid); mov.append(100*(mid/t.paid-1))
print('first mark, median parts in % of paid: charges',round(np.median(fee),2),'half the spread',round(np.median(spr),2),'price move and paid-vs-mid',round(np.median(mov),2),'| whole first mark',round(np.median([100*t.mark[0]/t.cost for t in S]),2)); print('first eligible second: median',round(np.median([t.t[0] for t in S]),2),'s')
