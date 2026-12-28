"""Shared: the table of looks (one row per start, contract and look), the ways of saying what the option will be worth, day resampling."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pickle,numpy as np
from scipy.special import ndtr
SPY=365*86400.
def b76(F,K,T,s,call):
    T=np.maximum(T,1e-9);sT=np.maximum(s*np.sqrt(T),1e-6);d1=np.log(F/K)/sT+sT/2;c=F*ndtr(d1)-K*ndtr(d1-sT);return np.where(call,c,c-F+K)
def table(dec=False):
    """dec False: the fit days only (to 30 Nov). True: December only. Looks ending at 15:20 or later are dropped: the index is then an auction value."""
    P=pickle.load(open('state.pkl','rb'));c=P['col'];L=P.get('lab_fwd',{});D={k:[] for k in c[:21]+['day','h','mid1','bid1','ask1','S1','F1','Fs1','iv1','FL','ivoL']}
    for n,d in enumerate(P['days']):
        if (d>='2026-12-01')!=dec:continue
        A=P['R'][d]
        for h in (5,10,15,20):
            for k in c[:21]:D[k].append(A[:,c.index(k)])
            for k in ('mid','bid','ask','S','F','Fs','iv'):D[k+'1'].append(A[:,c.index(f'{k}{h}')])
            fl,vl=(L[d].T if d in L else (A[:,c.index('Fs')],A[:,c.index('ivo')]));D['FL'].append(fl);D['ivoL'].append(np.where(np.isfinite(vl),vl,A[:,c.index('ivo')]));D['day'].append(np.full(len(A),n));D['h'].append(np.full(len(A),h))
    D={k:np.concatenate(v) for k,v in D.items()};ok=(D['i']*5+33300+D['h']*60<55200)&np.isfinite(D['mid1'])&np.isfinite(D['S'])&np.isfinite(D['S1'])&np.isfinite(D['Fs1'])&np.isfinite(D['ivo']);D={k:v[ok] for k,v in D.items()}
    D['names']=P['days'];D['call']=D['rr']==0;D['exp']=D['exp']==1;D['qty']=np.floor(1e5/(65*D['ask']))*65;D['real']=D['mid1']-D['mid'];return D
def ways(D,x,h=None):
    """Change of the middle price that each way says for a move of x points (index or forward) after h minutes."""
    h=D['h'] if h is None else h;d,g,th=D['delta'],D['gamma'],D['theta']*375/1440;w={'a delta':d*x};w['b +gamma']=w['a delta']+.5*g*x*x
    w['c1 +decay calendar']=w['b +gamma']+th*h;w['c2 +decay engine']=w['b +gamma']+D['theta']*h;w['c3 +decay trading']=w['b +gamma']+th*D['k']*h
    FL,VL=D.get('FL',D['Fs']),D.get('ivoL',D['ivo']);lab=lambda m:b76(FL+x,D['K'],np.maximum(D['T']-m*60/SPY,1e-9),np.maximum(VL+D['drift']*m*60+D['beta']*x,.01),D['call'])-b76(FL,D['K'],D['T'],VL,D['call'])   # the page keeps the Lab's own forward
    w['d page']=lab(h);w['d5 page, 5 min']=lab(5.);return w
def k0(D,x,b=0.,h=None,clock=True):
    """Black-76 at the option's own volatility, trading clock, volatility moved by b per point."""
    h=D['h'] if h is None else h;return b76(D['Fs']+x,D['K'],np.maximum(D['T']-h*60*(D['k'] if clock else 1.)/SPY,1e-9),np.maximum(D['iv']+b*x,.01),D['call'])-b76(D['Fs'],D['K'],D['T'],D['iv'],D['call'])
def boot(day,v,n=2000,f=None,seed=7):
    """Range of the average of v when whole days are drawn again."""
    u,i=np.unique(day,return_inverse=True);s=np.bincount(i,v);c=np.bincount(i);r=np.random.default_rng(seed).integers(len(u),size=(n,len(u)));m=s[r].sum(1)/c[r].sum(1);return np.percentile(m,[2.5,97.5])
def groups(D,x):
    a=np.abs(x);return {'20':(a>=15)&(a<=25),'40':(a>=35)&(a<=45),'still':a<=5}
