from c1 import *
Y=pd.read_pickle('y.pkl'); Y['why']=None; rng=np.random.default_rng(5); RUL=[]
def fsig(D): return W.fsm2(D)
def cutx(D,k,s,ce,exp,X,lev,px):
    r,q,w=exitc(D,k,s,ce,exp,px=px); f=fsm(D); g=1 if ce else -1; z=np.flatnonzero((f[s+1:q]-lev)*g<=-X)
    if not len(z): return r,q,w
    j=s+1+z[0]+1
    while j<B.N-1 and not D.bid[k,j]>0: j+=1
    return (D.bid[k,j]/px-1)*100-B.FEES,j,'FB'
def alt(D,K,rr,exp,s):
    key=f'NIFTY|OPT|{exp}|{int(K)}|{rr}'; return D.ix.get(key)
out={}; put=lambda n,*r:out.setdefault(n,[]).append(r)
def psig(D,pb,newx):
    f=fsig(D); S=pd.Series(f); hi=S.shift(1).rolling(600).max().values; lo=S.shift(1).rolling(600).min().values; v=(S-S.shift(150)).values; arm=None; o=[]
    for i in range(1560,20400):
        c=f[i]; s=1 if c>hi[i] and v[i]>=20 else -1 if c<lo[i] and -v[i]>=20 else 0
        if s and not (newx and arm and arm[0]==s and abs(arm[2]-arm[3])>=pb*abs(arm[2]-arm[1])):
            if arm is None or arm[0]!=s: arm=[s,f[i-150],c,c,i]
            else: arm[2]=max(arm[2],c) if s>0 else min(arm[2],c); arm[3]=arm[2]
            continue
        if arm is None: continue
        if i-arm[4]>900: arm=None; continue
        s=arm[0]; old=arm[2]; hit=(c-old)*s>0
        if not hit: arm[3]=min(arm[3],c) if s>0 else max(arm[3],c)
        imp=abs(old-arm[1]); ret=abs(old-arm[3])
        if imp<=0 or ret<pb*imp:
            if hit: arm[2]=c; arm[3]=c
            continue
        if ret>(.9 if newx else .75)*imp: arm=None; continue
        if hit if newx else (c-arm[3])*s>=5: o.append((i,'CE' if s>0 else 'PE')); arm=None
    return o
E_=Y[Y.exp]
for d,x in E_.groupby('day'):
    D=B.day(d); f=fsm(D); ex=x.expiry.iloc[0]
    for r in x.itertuples():
        px=D.ask[r.k,r.s]; rr='CE' if r.ce else 'PE'; g=1 if r.ce else -1; b=exitc(D,r.k,r.s,r.ce,True); put('copy',d,r.t_in,b[0],r.cost)
        t=r.s-2; lev=np.nanmax(f[t-600:t-1]) if r.ce else np.nanmin(f[t-600:t-1])
        for X in (5,10,15): put(f'F{X}',d,r.t_in,cutx(D,r.k,r.s,r.ce,True,X,lev,px)[0],b[0])
        for w,n in ((50,'D+50'),(100,'D+100'),(-50,'D-50')):
            k=alt(D,r.K-g*w,rr,ex,r.s)
            if k is not None and D.ask[k,r.s]>0 and D.age[k,r.s]<=5: put(n,d,r.t_in,exitc(D,k,r.s,r.ce,True)[0],b[0])
    for _ in range(200):
        s=int(rng.integers(1560,20400)); ce=bool(rng.integers(2)); k=pick(D,s,'CE' if ce else 'PE',50,ex)
        if k is None: continue
        b=exitc(D,k,s,ce,True); put('rnd',d,s,b[0],0.)
        for X in (5,10,15): put(f'rndF{X}',d,s,cutx(D,k,s,ce,True,X,f[s],D.ask[k,s])[0],b[0])
for d in Q.DAYS:                      # new entry on every expiry day of the tape
    if d not in set(E_.day): continue
    D=B.day(d); ex=E_[E_.day==d].expiry.iloc[0]
    for n,pb,nx in (('C30',.3,0),('C50',.5,0),('C50new',.5,1)):
        free=0
        for i,rr in psig(D,pb,nx):
            if i<free: continue
            k=pick(D,i+2,rr,50,ex)
            if k is None: continue
            r=exitc(D,k,i+2,rr=='CE',True); put(n,d,i+2,r[0],0.); free=r[1]+60
pickle.dump(out,open('tape.pkl','wb'))
dy=lambda v:((1+np.asarray(v)/100).prod()-1)*100
def rep(n,a,b=None):
    a=pd.DataFrame(a,columns=['day','t','new','old']); print(f'{n:8s}',len(a),'lost',(a.new<=0).sum(),'was',(a.old<=0).sum(),'avg',round(a.new.mean(),2),'was',round(a.old.mean(),2),'changed',(abs(a.new-a.old)>.01).sum(),'saved',((a.new>0)&(a.old<=0)).sum(),'winners lost',((a.new<=0)&(a.old>0)).sum(),'by day',{k[5:]:(round(g.new.sum()),round(g.old.sum())) for k,g in a.groupby('day')} if not n.startswith('rnd') else '')
for n,v in out.items(): rep(n,v)
