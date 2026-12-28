"""Fit days only (or 'dec' later): what in the page's way does harm; how far the forward moves for one index point; does volatility fall when Nifty rises."""
from core import *
import sys,time
dec=len(sys.argv)>1 and sys.argv[1]=='dec';D=table(dec);r=D['real'];xs=D['S1']-D['S'];xf=D['Fs1']-D['Fs'];h=D['h'];ex=D['exp']
def lab(x,beta=1,drift=1,k=False):
    m=h*60*(D['k'] if k else 1.)
    return b76(D['Fs']+x,D['K'],np.maximum(D['T']-m/SPY,1e-9),np.maximum(D['ivo']+drift*D['drift']*h*60+beta*D['beta']*x,.01),D['call'])-b76(D['Fs'],D['K'],D['T'],D['ivo'],D['call'])
print('DAYS','December' if dec else 'Oct+Nov')
print('1. the page (Forecast Lab what-if), move on the forward, looks with a move of about 20 or 40: mean size [average]')
u=groups(D,xf);u=u['20']|u['40']
for n,a in (('as it is',(1,1)),('without the drift',(1,0)),('without the learned response',(0,1)),('without both',(0,0)),('without both, trading clock',(0,0,True))):
    e=(r-lab(xf,*a))[u];print(f"   {n:32s} all {np.abs(e).mean():.3f} [{e.mean():+.3f}]  expiry {np.abs(e[ex[u]]).mean():.3f}  other {np.abs(e[~ex[u]]).mean():.3f}")
print('   learned response per +20 points, volatility points: 10,50,90 of the looks',np.round(np.percentile(D['beta'],[10,50,90])*2000,2),'| drift per 10 min',np.round(np.percentile(D['drift'],[10,50,90])*600*100,2))
print('2. forward points for one index point (least squares through zero), whole days drawn again')
one=(D['rr']==0)
def slope(m,x,y,n=1000):
    u_,i=np.unique(D['day'][m],return_inverse=True);a=np.bincount(i,x[m]*y[m]);b=np.bincount(i,x[m]**2);g=np.random.default_rng(7).integers(len(u_),size=(n,len(u_)));s=a[g].sum(1)/b[g].sum(1);return a.sum()/b.sum(),*np.percentile(s,[2.5,97.5])
for hh in (5,10,15,20):
    print(f"   {hh:2d} min: other days {'%.3f (%.3f to %.3f)'%slope(one&(h==hh)&~ex,xs,xf)}   expiry {'%.3f (%.3f to %.3f)'%slope(one&(h==hh)&ex,xs,xf)}   | index for one forward point, all days {'%.3f (%.3f to %.3f)'%slope(one&(h==hh),xf,xs)}")
print('3. does the volatility of the bought strike fall when Nifty rises? volatility points for +20 forward points')
div=(D['iv1']-D['iv'])*100;ok=np.isfinite(div)
for n,m in (('other days call',~ex&D['call']),('other days put',~ex&~D['call']),('expiry call',ex&D['call']),('expiry put',ex&~D['call'])):
    a=slope(m&ok&(xf>0),xf,div);b=slope(m&ok&(xf<0),xf,div);c=slope(m&ok,xf,div);print(f"   {n:16s} all {20*c[0]:+.3f} ({20*c[1]:+.3f} to {20*c[2]:+.3f})  when rising {20*a[0]:+.3f} ({20*a[1]:+.3f} to {20*a[2]:+.3f})  when falling {20*b[0]:+.3f} ({20*b[1]:+.3f} to {20*b[2]:+.3f})  vega {np.median(D['vega'][m]):.1f} Rs a point")
print('4. average error of plain Black-76 with a trading clock (K0), forward yardstick, rupees a unit, by direction (day range)')
e=r-k0(D,xf);G=groups(D,xf)
for g in ('20','40'):
    for n,m in (('other',~ex),('expiry',ex)):
        for c in (True,False):
            o=[]
            for s in (1,-1):
                q=G[g]&m&(D['call']==c)&(np.sign(xf)==s);o.append(f"{'+' if s>0 else '-'}{g} {e[q].mean():+.2f} ({'%+.2f to %+.2f'%tuple(boot(D['day'][q],e[q],1000))})")
            print('  ',n,'call' if c else 'put ',' | '.join(o))
