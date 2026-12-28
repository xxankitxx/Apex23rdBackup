"""Ideas 1-5 and 8 rebuilt on all 46 taped days (one-second prices). Saves every trade to tape2.pkl"""
from lib import *
import pickle
sp=spots(); jb=jband(); ds=B.days(); al=sorted(sp); print('band days in file',sum(d in jb for d in ds)); R={}; add=lambda n,r:R.setdefault(n,[]).extend(r); RC=[]; rng=np.random.default_rng(4)
def iv_sig(S,fut,opt,N): pass
for d in ds:
    S=Tape(d); z=S.dte0; y=sp[al[al.index(d)-1]][1:]; b=float(np.median(S.f[600:900]-S.sp[600:900])); lv=(y[0]+b,y[1]+b)
    s0=sq_sig(S); X=sqx(z); m=M['sq'][z]; add('sq base',seq(S,s0,X,m))
    add('sq edge-5',seq(S,s0,X,m,lvl=lambda sg,x:(x[1]+1-6) if sg>0 else (x[0]-1+6))); add('sq middle',seq(S,s0,X,m,lvl=lambda sg,x:(x[0]+x[1])/2)); add('sq far edge',seq(S,s0,X,m,lvl=lambda sg,x:x[0] if sg>0 else x[1]))
    add('sq box .8',seq(S,sq_sig(S,C=.8),X,m)); add('sq 10-min box',seq(S,sq_sig(S,W=600),X,m)); add('sq day .10%',seq(S,sq_sig(S,M0=.001),X,m))
    rv=dict(cool=300,cap=6); r0=rv_sig(S)
    base=[] if z else seq(S,r0,RVX,46,**rv); add('rv base',base); add('rv expiry too',seq(S,r0,RVX,46,**rv)); add('rv 10 min old',[] if z else seq(S,rv_sig(S,600),RVX,46,**rv)); add('rv yesterday too',[] if z else seq(S,sorted(rv_sig(S,1200,lv),key=lambda x:x[0]),RVX,46,**rv))
    add('nb base',nb_run(S,jb.get(d))); [add(f'nb again {k}',nb_run(S,jb.get(d),k)) for k in (5,15,30)]
    if not z:
        c=ch_sig(S); add('ch base',seq(S,c,LADN,44)); [add(f'ch rent {k}',seq(S,ch_sig(S,k),LADN,44)) for k in (1.25,1.5,2.0)]
    for tag,XX,mm in(('sq',X,m),('rv',RVX,46),('nb',LADN,46)):
        for i in rng.integers(2700,18900,24):
            sg=int(rng.choice([-1,1])); k=S.pick(int(i),sg,mm); r=k and S.trade(int(i),sg,k,XX)
            if r: RC.append((tag,d,int(i),sg,k[0],r[0],r[1],r[2]))
pickle.dump((R,RC),open('tape2.pkl','wb')); print({k:len(v) for k,v in R.items()},len(RC))
