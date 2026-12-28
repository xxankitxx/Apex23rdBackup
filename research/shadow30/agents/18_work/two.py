import numpy as np,os,sys,math,pickle
C=sys.argv[1]; NB=375; COST=.51; DAYS=sorted(f[:10] for f in os.listdir(C)); H1=set(DAYS[:len(DAYS)//2]); rng=np.random.default_rng(7)
def ff(a):
    a=a.astype(float); 
    for m in range(1,NB):
        if not np.isfinite(a[m,3]): a[m]=a[m-1,3]
    return a
closes=[]; R={}
def add(n,d,m,c,s): R.setdefault(n,[]).append((d,m,c,s))
def opt(Z,k,s): return Z['O'].get((int(k),'c' if s>0 else 'p'))
def walk(o,m,last,up=None,dn=None,extra=None):
    """bought at minute m's open; stop counted before target; extra(q,en)->True sells at that bar's close"""
    en=o[m,0]
    for q in range(m,last):
        if dn is not None and o[q,2]<=en*(1-dn/100): return 100*(min(en*(1-dn/100),o[q,0])/en-1)-COST,q
        if up is not None and o[q,1]>=en*(1+up/100): return 100*(max(en*(1+up/100),o[q,0])/en-1)-COST,q
        if extra is not None and extra(q,en): return 100*(o[q,3]/en-1)-COST,q
    return 100*(o[last,0]/en-1)-COST,last
def ok(o,m): return o is not None and np.isfinite(o[m,0]) and o[m,0]>5
N=lambda x:.5*(1+math.erf(x/2**.5))
def bsiv(px,S,K,t,s):
    lo,hi=.02,2.
    for _ in range(40):
        v=(lo+hi)/2; q=v*t**.5; d1=(math.log(S/K)+v*v*t/2)/q; p=S*N(d1)-K*N(d1-q) if s>0 else K*N(q-d1)-S*N(-d1)
        lo,hi=(v,hi) if p<px else (lo,v)
    return v
prev=None; hist=[]
for d in DAYS:
    z=np.load(f'{C}/{d}.npz'); sp=ff(z['sp']); b=np.flatnonzero(np.isfinite(sp[:,3]))[0]; sp[:b]=sp[b,0]
    Z=dict(O={(int(k),str(r)):ff(a) for k,r,a in zip(z['k'],z['r'],z['o'])}); cl=sp[:,3]; dte0=str(z['exp'])==d
    import datetime as dt
    dleft=(dt.date.fromisoformat(str(z['exp']))-dt.date.fromisoformat(d)).days
    atm=lambda m:round(cl[m-1]/50)*50
    # 7 fade20
    if len(hist)>=11:
        sig=np.std(np.diff(np.log(hist[-21:])),ddof=1)*sp[0,0]; last={1:-99,-1:-99}; bz=0
        for m in range(21,330):
            mv=cl[m-1]-cl[m-21]; s=-1 if mv>=.6*sig else 1 if mv<=-.6*sig else 0
            if s and m-last[s]>=20:
                last[s]=m; o,o2=opt(Z,atm(m),s),opt(Z,atm(m),-s)
                if ok(o,m) and ok(o2,m) and m>=bz:
                    c,q=walk(o,m,m+30,20,10); tag='fade20 exp' if dte0 else 'fade20'; add(tag,d,m,c,s); add(tag+' opposite',d,m,walk(o2,m,m+30,20,10)[0],-s); bz=q
                    for _ in range(4):
                        x=int(rng.integers(21,330)); y=1 if rng.random()<.5 else -1; oo=opt(Z,atm(x),y)
                        if ok(oo,x): add(tag+' random',d,x,walk(oo,x,x+30,20,10)[0],y)
    hist.append(cl[-1])
    # 4 first 12-minute break +40/-20, one at a time
    m=13; nr=0
    while m<330:
        hi,lo=sp[m-13:m-1,1].max(),sp[m-13:m-1,2].min(); s=1 if cl[m-1]>hi else -1 if cl[m-1]<lo else 0
        if s and ok(o:=opt(Z,atm(m),s),m):
            c,q=walk(o,m,360,40,20); add('brk12 40/20',d,m,c,s); c1,_=walk(o,m,360,10,10); add('brk12 10/10',d,m,c1,s)
            if ok(o2:=opt(Z,atm(m),-s),m): add('brk12 40/20 opposite',d,m,walk(o2,m,360,40,20)[0],-s)
            m=q+1; nr+=1; continue
        m+=1
    m=13
    for _ in range(nr):
        if m>=330: break
        m+=int(rng.integers(0,6)); y=1 if rng.random()<.5 else -1
        if m<330 and ok(oo:=opt(Z,atm(m),y),m): c,q=walk(oo,m,360,40,20); add('brk12 random 40/20',d,m,c,y); m=q+1
    # 3 minute pushes of 15+ points, 30-minute move with or against
    m=31
    while m<340:
        v=cl[m-1]-cl[m-2]; s=1 if v>=15 else -1 if v<=-15 else 0
        if s and ok(o:=opt(Z,atm(m),s),m):
            bs=[0.]
            def tr(q,en,s=s,bs=bs,e=cl[m-1]):
                bs[0]=max(bs[0],(cl[q]-e)*s); g=(cl[q]-e)*s; return g<=-12 or (bs[0]>=12 and bs[0]-g>=12)
            c,q=walk(o,m,min(m+30,360),None,None,tr); add('push with trend' if (cl[m-1]-cl[m-31])*s>=20 else 'push other',d,m,c,s); m=q+1; continue
        m+=1
    # 6b failed break of the day's extreme, level 20 or 10 minutes old, normal days
    if not dte0:
        for age in (20,10):
            for sg in (1,-1):
                x=cl*sg; lv=x[0]; li=0; ep=None; bz=0
                for m in range(1,316):
                    if ep is None and x[m]>lv and m-li>=age: ep=[lv,m,x[m]]
                    elif ep is not None:
                        ep[2]=max(ep[2],x[m])
                        if m-ep[1]>15 or ep[2]-ep[0]>30: ep=None
                        elif x[m]<=ep[0]-3:
                            if ep[2]-ep[0]>=3 and m+1>=45 and m+1>=bz and ok(o:=opt(Z,atm(m+1),-sg),m+1):
                                c,q=walk(o,m+1,m+41,20,13); add(f'fbreak {age}',d,m+1,c,-sg); bz=q+5
                            ep=None
                    if x[m]>lv: lv,li=x[m],m
    # 1 Leader's normal-day pullback with the age of the arming breakout
    if not dte0:
        arm=None; bz=0
        for m in range(21,344):
            v=cl[m]-cl[m-20]; hi,lo=cl[m-20:m].max(),cl[m-20:m].min(); s=1 if cl[m]>hi and v>=40 else -1 if cl[m]<lo and v<=-40 else 0
            if s:
                if arm is None or arm[0]!=s: arm=[s,cl[m-20],cl[m],cl[m],m]
                else: arm[2]=arm[3]=cl[m]
                continue
            if arm is None: continue
            if m-arm[4]>15: arm=None; continue
            s=arm[0]; arm[2]=max(arm[2]*s,sp[m,1 if s>0 else 2]*s)*s; arm[3]=min(arm[3]*s,sp[m,2 if s>0 else 1]*s)*s
            im=abs(arm[2]-arm[1]); rt=abs(arm[2]-arm[3])
            if rt>.75*im: arm=None; continue
            if rt>=.5*im and (cl[m]-arm[3])*s>=5:
                a=m-arm[4]; arm=None; k=atm(m+1)-50*s; o=opt(Z,k,s)
                if m+1>=bz and ok(o,m+1):
                    st=[cl[m],0.]
                    def ex(q,en,s=s,st=st):
                        st[0]=max(st[0]*s,cl[q]*s)*s; g=o[q,3]/en-1; st[1]=max(st[1],g); p=st[1]
                        fl=-9 if p<.08 else 0 if p<.25 else p*(.45+(p-.25)) if p<.5 else .7*p
                        return (st[0]-cl[q])*s>=40 or g<=fl
                    c,q=walk(o,m+1,min(m+91,370),None,15,ex); add('leader pb age>11' if a>11 else 'leader pb fresh',d,m+1,c,s); bz=q+1
                    for cut in (8,13): add(f'leader pb age>{cut}',d,m+1,c,s) if a>cut else None
    # pullback family, normal days: 45-minute impulse 60+, buy at 50-78 % back; exits: origin, target, -10 %, gain trail, levels
    if not dte0:
        done=None; bz={}; orh,orl=sp[:45,1].max(),sp[:45,2].min()
        for m in range(10,329):
            w=slice(max(0,m-44),m+1); ih=w.start+int(sp[w,1].argmax()); il=w.start+int(sp[w,2].argmin()); hi,lo=sp[ih,1],sp[il,2]; rg=hi-lo
            if rg<60 or ih==il: continue
            s=1 if ih>il else -1; ei=max(ih,il); 
            if m-ei<1 or done==(s,ei): continue
            org,ext=(lo,hi) if s>0 else (hi,lo); f=(ext-cl[m])*s/rg; fm=max((ext-(sp[ei+1:m+1,2].min() if s>0 else sp[ei+1:m+1,1].max()))*s/rg,0)
            if fm>.80 or not .5<=f<=.78: continue
            done=(s,ei); o=opt(Z,atm(m+1),s); M=m+1
            if not ok(o,M): continue
            tgt=ext+s*rg; px=o[M,0]
            LV=[orh,orl] if M>=45 else []; LV+=[sp[:M,1].max(),sp[:M,2].min()]
            if prev: LV+=list(prev)
            real=[x for x in LV if (x-cl[m])*s>5]
            def mk(arm=20.,keep=.8,mh=None,lev=None,s=s,e0=cl[m]):
                st=[0.,e0]; lv=sorted(lev or [],key=lambda x:x*s)
                def ex(q,en):
                    if (cl[q]-org)*s<=0 or (cl[q]-tgt)*s>=0: return True
                    if arm:
                        g=100*(o[q,3]/en-1); st[0]=max(st[0],g)
                        if st[0]>=arm and g<=keep*st[0]: return True
                    if mh and q-M>=mh-1: return True
                    if lv:
                        b0=st[1]
                        def chk(best,now):
                            for x in lv:
                                g=(best-x)*s
                                if -5<=g<=5: return (best-now)*s>=10
                                if g<-5: return False
                            return False
                        st[1]=max(b0*s,sp[q,1 if s>0 else 2]*s)*s
                        if chk(st[1],cl[q]): return True
                    return False
                return ex
            en=o[M,0]; L=345
            t=dleft/365+(375-M)/375/365; iv=bsiv(px,cl[m],atm(M),t,s); q_=iv*t**.5; d1=(math.log(cl[m]/atm(M))+iv*iv*t/2)/q_; dl=N(d1) if s>0 else N(-d1); ph=math.exp(-d1*d1/2)/(2*math.pi)**.5; gm=ph/cl[m]/q_; th=cl[m]*ph*iv/(2*t**.5)/365/1440
            need=.1*px+15*th; req=(-dl+(dl*dl+2*gm*need)**.5)/gm; r15=sp[max(0,m-14):m+1,1].max()-sp[max(0,m-14):m+1,2].min()
            base,q=walk(o,M,L,None,10,mk())
            res={'pb base':base,'pb tt8':walk(o,M,L,None,10,mk(8.,.7))[0],'pb mh15':walk(o,M,L,None,10,mk(mh=15))[0],'pb nolevel':base,'pb level real':walk(o,M,L,None,10,mk(lev=real))[0]}
            sh=[]
            for _ in range(30):
                off=[x+(rng.integers(15,86)*(1 if rng.random()<.5 else -1)) for x in LV]; sh.append(walk(o,M,L,None,10,mk(lev=[x for x in off if (x-cl[m])*s>5]))[0])
            R.setdefault('SHIFT',[]).append((d,sh))
            free=M>=bz.get(d,0); bz[d]=max(bz.get(d,0),q+1) if free else bz.get(d,0)
            if not free: R['SHIFT'].pop(); continue
            for n,c in res.items(): add(n,d,M,c,s)
            add('pb req refused' if req>max(r15,1) else 'pb req kept',d,M,base,s)
            x=int(rng.integers(20,329)); y=1 if rng.random()<.5 else -1; o=opt(Z,atm(x),y); M=x; org,tgt=(-1e9,1e9) if y>0 else (1e9,-1e9)
            if ok(o,x):
                for n,a in (('rnd base',(20.,.8,None)),('rnd tt8',(8.,.7,None)),('rnd mh15',(20.,.8,15))): add(n,d,x,walk(o,x,L,None,10,mk(*a,s=y,e0=cl[x-1]))[0],y)
    prev=(sp[:,1].max(),sp[:,2].min(),cl[-1])
pickle.dump((DAYS,R),open(C+'/../two_res.pkl','wb'))
