from core import *
A=[t for t in load(lambda m:m['acct'])]; print('account trades',len(A),'days',len({t.day for t in A}),'without any mark',sum(not len(t.j) for t in A))
won=[t for t in A if t.net>0]; print('won',len(won),'lost',sum(t.net<0 for t in A),'sum',round(sum(t.net for t in A),2),'days up',sum(sum(t.net for t in A if t.day==d)>0 for d in {t.day for t in A}))
S=[t for t in A if t.screen]; print('SCREEN',len(S),'first mark negative of all 334:',sum(len(t.j)>0 and t.mark[0]<0 for t in A))
def row(name,f): print(f'{name:55s}',*[sum(1 for t in S if t.day[5:7]==m and f(t)) for m in ('10','11','12')],sum(1 for t in S if f(t)))
W=lambda t:t.net>0
hi=lambda t:100*(t.b.max()/t.paid-1); lo=lambda t:100*(t.b.min()/t.paid-1)
row('usable',lambda t:1);row('winners',W);row('losers',lambda t:t.net<0);row('first mark red',lambda t:t.mark[0]<0);row('winners first red',lambda t:W(t) and t.mark[0]<0);row('losers first red',lambda t:t.net<0 and t.mark[0]<0)
row('losses with no positive net mark',lambda t:t.net<0 and t.mark.max()<=0);row('losses bid high >=5%',lambda t:t.net<0 and round(hi(t),9)>=5);row('losses bid high >=10%',lambda t:t.net<0 and round(hi(t),9)>=10);row('winners bid 5% below paid',lambda t:W(t) and round(lo(t),9)<=-5)
pct=lambda t:100*t.mark[0]/t.cost
print('median first mark %: winners',round(median([pct(t) for t in S if W(t)]),3),'losers',round(median([pct(t) for t in S if not W(t)]),3))
F=[(t,t.mark[t.full][0]) for t in S if t.full.any() and t.t[t.full][0]<=5]; print('sized within 5 s',len(F),'winners',sum(W(t) for t,_ in F),'red',sum(W(t) and v<0 for t,v in F),'losers',sum(not W(t) for t,_ in F),'red',sum((not W(t)) and v<0 for t,v in F))
for full in (False,True):
    print('FULL QUANTITY' if full else 'TOP BID')
    for h in (5,15,30,60,120,300,600):
        x=[(t,at(t,h,full)) for t in S]; x=[(t,v) for t,v in x if v is not None]; n=[(t,v) for t,v in x if v<0]; p=[(t,v) for t,v in x if v>=0]
        s=lambda y:f"{sum(W(t) for t,_ in y)}/{len(y)}"
        print(f'{h:4d}s  negative {s(n)}  nonneg {s(p)} | better than mark {sum(t.net>v for t,v in n)}/{len(n)} {sum(t.net>v for t,v in p)}/{len(p)} | median change % of cost {median([100*(t.net-v)/t.cost for t,v in n]):.2f} {median([100*(t.net-v)/t.cost for t,v in p]):.2f} | sum {sum(t.net-v for t,v in n):.0f} {sum(t.net-v for t,v in p):.0f}')
c=[t for t in S if t.to-t.ti<60]; print('closed before 60 s: lost',sum(not W(t) for t in c),'won',sum(W(t) for t in c),'open',len(S)-len(c),'with a top mark',sum(at(t,60) is not None for t in S),'with a full mark',sum(at(t,60,True) is not None for t in S))
