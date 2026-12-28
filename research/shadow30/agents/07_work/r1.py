from fwd import *
import pickle
sim.fsm=fsm2; b=base(); T=Q.t30(); EE=Q.early(); ALL=pd.concat([EE,T]); DAYS=Q.E16+Q.L30; rng=np.random.default_rng(7)
b['dayset']=np.where(b.day.isin(Q.L30),'30','early'); EXPD=sorted(b[b.dte==0].day.unique())
R=[]        # idea,setting,day,t_in,cost,tag   new-version trades
OLD={}      # idea -> old trades
ctl={}
def add(idea,st,rows): 
    for r in rows: R.append((idea,st)+tuple(r))
Y=[(r.day,r.t_in,r.cost,'same') for r in b.itertuples()]
# A
for st,src in (('9t normal','c20_9t'),('9s normal','c20_9s'),('9t normal less 9s refusals','x')):
    rows=[(r.day,r.t_in,r.cost,'same') for r in b.itertuples() if r.dte==0]
    n=ALL[(ALL.dte>0)&(ALL.book==('c20_9t' if src=='x' else src))]
    if src=='x':
        s=ALL[(ALL.dte>0)&(ALL.book=='c20_9s')]; n=n[[((s.day==r.day)&(s.rr==r.rr)&(s.strike==r.strike)&((s.t_in-r.t_in).abs()<=5)).any() for r in n.itertuples()]]
    dd=set(n.day); rows+=[(r.day,r.t_in,r.cost,'normal') for r in n.itertuples()]
    a0=min(ALL[ALL.book==('c20_9t' if src=='x' else src)].day); rows+=[(r.day,r.t_in,r.cost,'same') for r in b.itertuples() if r.dte>0 and r.day<a0]
    add('A',st,rows)
feat=[]; cx={}
SL=(.15,.20,.25,.35); CL=(900,1800,2700,5400)
CF={(s,c):[] for s,c in [(x,900) for x in SL]+[(.15,x) for x in CL[1:]]}; RC={k:[] for k in CF}
late={s:[] for s in (14*3600+55*60,15*3600+5*60,15*3600+15*60)}; Bc={s:[[],[]] for s in late}
EV=(('40',40,0),('60',60,0),('40 day extreme',40,1)); Er={e[0]:[] for e in EV}; Ec={e[0]:[[],[]] for e in EV}; Eadd={e[0]:[] for e in EV}
for d in sorted(b.day.unique()):
    D=B.day(d); g=b[b.day==d]; f=fsm2(D); ex=g.dte.iloc[0]==0
    if ex:
        for r in g.itertuples():
            i=D.sec(r.t_in)-2; sg=1 if r.rr=='CE' else -1; z=f[960:i]*sg; h=f[max(960,i-3600):i]
            feat.append((d,r.t_in,r.cost,np.nanmax(z)-f[i]*sg,(np.nanmax(h)-np.nanmin(h))/r.ask if r.ask>0 else np.nan))
        for (sl,cl),L in CF.items():
            free=0
            for r in g.itertuples():
                s=D.sec(r.t_in)
                if s<free: continue
                n,q,w=exitc(D,D.ix[B.key(r)],s,r.rr=='CE',True,sl=sl,clock=cl,last=22800); L.append((d,r.t_in,n,w)); free=q
        ks=[k for k in D.keys if '|OPT|' in k and k.split('|')[2]==d]
        for _ in range(150):
            k=D.ix[ks[rng.integers(len(ks))]]; s=int(rng.integers(1560,20400)); a=D.ask[k,s]
            if not (a>25 and a<220 and D.age[k,s]<=5): continue
            ce=D.keys[k].endswith('CE'); v={c:exitc(D,k,s,ce,True,sl=c[0],clock=c[1],last=22800)[0] for c in CF}
            for c in CF: RC[c].append((d,v[c]-v[(.15,900)]))
        for t1 in late:
            free=max([D.sec(x) for x in g.t_out]+[0])+60; got=[]
            for i,rr in sigs(D,True,t0=20400,t1=t1-9*3600):
                if i<free: continue
                k=pick(D,i+1,rr,50,d)
                if k is None: continue
                n,q,w=exitc(D,k,i+1,rr=='CE',True,last=22800); got.append((d,D.base+i+1,n,'added')); free=q+60
                k2=pick(D,i+1,'PE' if rr=='CE' else 'CE',50,d)
                if k2 is not None: Bc[t1][0].append(exitc(D,k2,i+1,rr!='CE',True,last=22800)[0])
            late[t1]+=got
            for _ in range(40):
                i=int(rng.integers(20400,t1-9*3600)); rr=('CE','PE')[rng.integers(2)]; k=pick(D,i,rr,50,d)
                if k is not None: Bc[t1][1].append(exitc(D,k,i,rr=='CE',True,last=22800)[0])
    else:
        exps=[k.split('|')[2] for k in D.keys if '|OPT|' in k]; e0=g.expiry.iloc[0]
        cm=pd.Series(f); 
        for nm,vm,ext in EV:
            S=sigs(D,False,vmin=vm)
            if ext:
                a=np.fmax.accumulate(np.nan_to_num(f,nan=-1e9)); z=-np.fmax.accumulate(np.nan_to_num(-np.where(np.isfinite(f),f,np.nan),nan=-1e9))
                S=[(i,rr) for i,rr in S if (f[i]>a[i-1] if rr=='CE' else f[i]<z[i-1])]
            free=0; it=iter(S); real=sorted([(D.sec(r.t_in),D.sec(r.t_out),r) for r in g.itertuples()],key=lambda t:t[0]); si=0; out=[]
            while True:
                while si<len(S) and S[si][0]+1<free: si+=1
                a=S[si][0]+1 if si<len(S) else 10**9; real=[x for x in real if x[0]>=free-60]; q0=real[0][0] if real else 10**9
                if a==q0==10**9: break
                if q0<=a:
                    _,to,r=real.pop(0); out.append((d,r.t_in,r.cost,'same')); free=to+60; continue
                i,rr=S[si]; si+=1; k=pick(D,a,rr,50,e0)
                if k is None: continue
                n,q,w=exitc(D,k,a,rr=='CE',False); out.append((d,D.base+a,n,'added')); Eadd[nm].append((d,n,dict(D=0))); free=q+60
                k2=pick(D,a,'PE' if rr=='CE' else 'CE',50,e0)
                if k2 is not None: Ec[nm][0].append(exitc(D,k2,a,rr!='CE',False)[0])
                j=int(rng.integers(1560,21600)); rr=('CE','PE')[rng.integers(2)]; k=pick(D,j,rr,50,e0)
                if k is not None: Ec[nm][1].append(exitc(D,k,j,rr=='CE',False)[0])
            Er[nm]+=out
nrm=[y for y,r in zip(Y,b.itertuples()) if r.dte>0]; xp=[y for y,r in zip(Y,b.itertuples()) if r.dte==0]
base_copy=nrm+CF[(.15,900)]
for t1,L in late.items(): add('B',time.strftime('%H:%M',time.gmtime(t1)),Y+L)
for x in CL[1:]: add('C',f'{x//60} min',nrm+CF[(.15,x)])
F_=pd.DataFrame(feat,columns='day t_in cost dist rp'.split()); F_.to_pickle('feat.pkl')
for X in (10,25,40): add('D',f'within {X}',nrm+[(r.day,r.t_in,r.cost,'same') for r in F_.itertuples() if r.dist<=X])
for nm in Er: add('E',nm,xp+Er[nm])
for x in SL[1:]: add('F',f'{int(x*100)} %',nrm+CF[(x,900)])
for X in (.5,.75,1.): add('G',f'{X}',nrm+[(r.day,r.t_in,r.cost,'same') for r in F_.itertuples() if r.rp>=X])
pickle.dump(dict(R=R,Y=Y,copy=base_copy,RC=RC,Bc=Bc,Ec=Ec,late=late,DAYS=DAYS),open('r1.pkl','wb'))
