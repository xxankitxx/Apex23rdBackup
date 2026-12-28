"""Look back: the rule as the page can compute it (no holiday list needed): the engine's decay as published on ordinary days, its calendar share on expiry day.
Also the band of the row after 10 minutes for 0, 20 and 40, and 60 recorded rows with the answers for the page's test."""
from core import *
from a4_band import simple
import json
def page_rule(D,x,h=None,f=1.12):
    h=D['h'] if h is None else h;z=f*x;return D['delta']*z+.5*D['gamma']*z*z+D['theta']*np.where(D['exp'],375/1440,1.)*h
if __name__=='__main__':
    keep=[]
    for dec in (False,True):
        D=table(dec);r=D['real'];x=D['S1']-D['S'];G=groups(D,x);v=G['20']|G['40'];A=np.abs(r-simple(D,x));B=np.abs(r-page_rule(D,x));lo,hi=boot(D['day'][v],(B-A)[v]);t=D['h']==10
        print('DAYS','December' if dec else 'Oct+Nov','| trading clock %.3f, page rule %.3f, difference %+.3f (%+.3f to %+.3f)'%(A[v].mean(),B[v].mean(),(B-A)[v].mean(),lo,hi))
        for n,m,b in (('still',G['still'],5.),('20',G['20'],5.),('40',G['40'],6.5)):
            c=100.*(B<=b)[m&t];l,h=boot(D['day'][m&t],c,1000);print(f"   after 10 minutes {n:5s} n {(m&t).sum():5d} 80 of 100 within {np.percentile(B[m&t],80):.2f} rupees a unit; band {b} holds {c.mean():.1f} ({l:.0f} to {h:.0f})")
        if dec:
            i=np.where(t&(G['20']|G['40']|G['still']))[0];i=np.random.default_rng(21).choice(i,60,replace=False)
            for j in i:keep.append(dict(day=D['names'][int(D['day'][j])],rr='CE' if D['call'][j] else 'PE',strike=float(D['K'][j]),expiry=bool(D['exp'][j]),bid=float(D['bid'][j]),ask=float(D['ask'][j]),delta=float(D['delta'][j]),gamma=float(D['gamma'][j]),theta=float(D['theta'][j]),vega=float(D['vega'][j]),iv=float(100*D['iv'][j]),qty=int(D['qty'][j]),want={str(y):float(page_rule({k:(q[j:j+1] if isinstance(q,np.ndarray) and len(q)==len(r) else q) for k,q in D.items()},float(y),10.)[0]) for y in (-40,-20,0,20,40)},real=float(r[j]),x=float(x[j])))
    json.dump(keep,open('rows60.json','w'))
