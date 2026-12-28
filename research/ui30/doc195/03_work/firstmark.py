"""Agent 03. How deep the first red reading is, how long winners stay red, and the neighbouring counts 84 / 130 / 44 of section 2."""
from record import *
def q(x): return [round(float(v),2) for v in np.percentile(x,[10,25,50,75,90])] if len(x) else None
A=load(lambda m:m['acct']); S=[t for t in A if t.screen]; P=[t for t in L if ok(t)]
for nm,X in(('account, 282 screened',S),('live pair',P)):
    f=[100*t.mark[0]/t.cost for t in X if len(t.mark)]; r=[v for v in f if v<0]
    print(nm,'first readings',len(f),'red',len(r),'depth 10/25/50/75/90 %',q(r),'shallower than 0.5 %',sum(v>-.5 for v in r),'than 1 %',sum(v>-1 for v in r),'than 2 %',sum(v>-2 for v in r))
    for w in(True,False):
        g=[t for t in X if len(t.mark) and t.mark[0]<0 and (t.net>0)==w]; first=[t.t[np.where(t.mark>0)[0][0]] if (t.mark>0).any() else None for t in g]; y=[v for v in first if v is not None]
        print('   ','won' if w else 'lost',len(g),'started red; went above cost at some reading',len(y),'after seconds 10/25/50/75/90 %',[round(v) for v in q(y)],'never',len(g)-len(y))
los=[t for t in S if t.net<0]; hi=lambda t:round(100*(t.b.max()/t.paid-1),9)
print('losses',len(los),'never above cost',sum(t.mark.max()<=0 for t in los),'above cost but bid high under 5 %',sum(t.mark.max()>0 and hi(t)<5 for t in los),'bid high 5 % or more',sum(hi(t)>=5 for t in los),'| with a positive full-quantity reading',sum(bool(t.full.any()) and t.mark[t.full].max()>0 for t in los),'without',sum(not(t.full.any() and t.mark[t.full].max()>0) for t in los))
