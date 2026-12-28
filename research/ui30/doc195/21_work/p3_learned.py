"""The Lab's what-if table with and without its learned volatility numbers, move on the options' forward, looks with a move of about 20 or 40."""
from core import *
import sys
def line(name,D,pick):
    x=D['Fs1']-D['Fs'];g=groups(D,x);m=(g['20']|g['40'])&pick;E={k:v[m] for k,v in D.items() if isinstance(v,np.ndarray) and len(v)==len(x)};x=x[m];real=E['real'];h=E['h']
    lab=lambda F,V,b,d:b76(F+x,E['K'],np.maximum(E['T']-h*60/SPY,1e-9),np.maximum(V+E['drift']*h*60*d+E['beta']*x*b,.01),E['call'])-b76(F,E['K'],E['T'],V,E['call'])
    old=abs(lab(E['FL'],E['ivoL'],1,1)-real);a=abs(lab(E['Fs'],E['ivo'],1,1)-real);ab=abs(lab(E['Fs'],E['ivo'],0,0)-real);b=abs(lab(E['FL'],E['ivoL'],0,0)-real)
    r=lambda u,v:'%.2f (%.2f to %.2f)'%((u-v).mean(),*boot(E['day'],u-v));dn=np.unique(E['day']);win=sum((old-ab)[E['day']==d].mean()>0 for d in dn)
    big=np.abs(old)>10
    print(f'{name:44s} looks {len(x):5d} days {len(dn):2d} | as it is {old.mean():.2f}  right forward only {a.mean():.2f}  no learned numbers only {b.mean():.2f}  both {ab.mean():.2f} | gain of both {r(old,ab)}, better on {win} of {len(dn)} days | gain of dropping the learned numbers once the forward is right {r(a,ab)}',flush=True)
for dec in (False,True):
    D=table(dec);n=D['names'];nm='December' if dec else 'October and November';all_=np.ones(len(D['day']),bool);line(nm,D,all_)
    if dec:
        out=np.isin(D['day'],[n.index('2026-12-01'),n.index('2026-12-08')]);line('December without 1 and 8 Dec',D,~out)
    line(nm+', expiry days',D,D['exp']);line(nm+', other days',D,~D['exp'])
