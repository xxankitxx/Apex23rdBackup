"""Looks back after December was read: decay a minute when Nifty stands still, single days, learned volatility in the Lab, flat band on real trades."""
from core import *
from a4_band import simple,FX
import a6_trades as t6
for dec in (False,True):
    D=table(dec);r=D['real'];ex=D['exp'];xf=D['Fs1']-D['Fs'];xs=D['S1']-D['S'];still=np.abs(xf)<=5;print('\nDAYS','December' if dec else 'Oct+Nov')
    print('1. Nifty (forward) within 5 points: rupees a minute a unit, really lost / engine publishes / trading clock / calendar')
    k=D['k']
    for n,m in (('expiry day',ex),('k under 3 (day before)',~ex&(k<3)),('k 3 and more',~ex&(k>=3))):
        q=m&still
        if q.sum()<50:continue
        z=-r[q]/D['h'][q];lo,hi=boot(D['day'][q],z,1000);th=-D['theta'][q];print(f"   {n:24s} n {q.sum():5d} days {len(np.unique(D['day'][q])):2d}  real {z.mean():.3f} ({lo:.3f} to {hi:.3f})  engine {th.mean():.3f}  trading {np.mean(th*375/1440*k[q]):.3f}  calendar {np.mean(th*375/1440):.3f}  | engine is {th.mean()/z.mean():.1f} times the real | quantity {np.median(D['qty'][q]):.0f}")
    G=groups(D,xf);v=G['20']|G['40'];x=xf
    A=ways(D,x)['d page'];Bq=b76(D['Fs']+x,D['K'],np.maximum(D['T']-D['h']*60/SPY,1e-9),D['ivo'],D['call'])-b76(D['Fs'],D['K'],D['T'],D['ivo'],D['call']);q=(np.abs(r-A)-np.abs(r-Bq))[v];lo,hi=boot(D['day'][v],q);dd=np.array([q[D['day'][v]==d].mean() for d in np.unique(D['day'][v])])
    print(f"2. Lab table as it is minus the same without its two learned volatility numbers: {q.mean():+.3f} rupees a unit ({lo:+.3f} to {hi:+.3f}), worse on {int((dd>0).sum())} of {len(dd)} days")
    e=r-k0(D,xf);print('3. single expiry days, plain Black-76 on the forward, mean size and average, calls | puts:')
    for d in np.unique(D['day'][ex]):
        o=[]
        for c in (True,False):
            m=v&(D['day']==d)&(D['call']==c);o.append(f"n {m.sum():4d} {np.abs(e[m]).mean():.2f} {e[m].mean():+.2f}" if m.sum() else 'none')
        print('  ',D['names'][int(d)],' | '.join(o))
    H=t6.get(dec);z=H['real']-simple(H,H['S1']-H['S']);m=H['lab']>0
    for n,a in (('all',m),('20',H['lab']==20),('40',H['lab']==40),('pair',m&(H['pair']==1)),('account',m&(H['acct']==1))):
        c=100.*(np.abs(z)<=5)[a];lo,hi=boot(H['day'][a],c,1000);print(f"4. real trades, flat band of 5 rupees: {n:8s} n {a.sum():4d} inside {c.mean():.1f} ({lo:.0f} to {hi:.0f}); 80 of 100 within {np.percentile(np.abs(z)[a],80):.2f}")
