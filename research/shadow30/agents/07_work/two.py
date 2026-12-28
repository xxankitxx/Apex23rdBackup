"""two years, real option minute bars. argument exp|norm"""
import sys,pickle,numpy as np,os
os.chdir('D:/ApexOptions/research/live23dec/N'); src=open("orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src); os.chdir('D:/ApexOptions/research/shadow30/agents/07_work')
rng=np.random.default_rng(4); mode=sys.argv[1]
def exX(o,sp,q,s,sl=.15,clk=15):
    e=o[q,0]; pk=e; fl=-1; bs=sp[q-1,3]
    for n in range(clk):
        m=q+n
        if m>=365: return o[365,0]/e-1,m
        O,H,L,C=o[m]
        if n>=15 and O<=e: return O/e-1,m
        st=max(1-sl,1+fl) if fl>-1 else 1-sl
        if L<=e*st: return min(st,O/e)-1 if n else st-1,m
        if pk/e-1>=.7 and L<=.92*pk: return min(.92*pk,O)/e-1,m
        pk=max(pk,H); g=pk/e-1
        if g>=.6: fl=max(fl,.7*g)
        elif g>=.15: fl=max(fl,.02,.2*g)
        c=sp[m,3]; bs=max(bs,c) if s>0 else min(bs,c)
        if g<.7 and (bs-c)*s>=25: return o[min(m+1,374),0]/e-1,m+1
    return o[min(q+clk,374),0]/e-1,q+clk
def exN(o,sp,q,s):
    e=o[q,0]; pk=e; fl=-1; bs=sp[q-1,3]; lp=0
    for n in range(90):
        m=q+n
        if m>=365: return o[365,0]/e-1,m
        O,H,L,C=o[m]; st=max(.85,1+fl)
        if L<=e*st: return min(st,O/e)-1 if n else st-1,m
        if H>pk: pk=H; lp=n
        g=pk/e-1; u=(g-.25)/.25
        if g>=.08: fl=max(fl,max(.02,.55*g) if n-lp>=2 else .02 if g<.25 else max(.02,g*(.45+.25*u)) if g<.5 else .7*g)
        c=sp[m,3]; bs=max(bs,c) if s>0 else min(bs,c)
        if (bs-c)*s>=40: return o[min(m+1,374),0]/e-1,m+1
    return o[min(q+90,374),0]/e-1,q+90
X=[d for d in days if (EXP[d]==d)==(mode=='exp')]; OUT={}; DF=[]; prev=None; lastc=None
def put(n,*r): OUT.setdefault(n,[]).append(r)
for d in days:
    if mode=='norm' and EXP[d]==d: continue
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); pv=prev; prev=(np.nanmax(sp[:,1]),np.nanmin(sp[:,2]),sp[-1,3])
    if (EXP[d]==d)!=(mode=='exp'): continue
    O={}; lo0,hi0=np.nanmin(sp[:,2])-200,np.nanmax(sp[:,1])+200
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],d+" 09:15",d+" 15:30")):
        if not lo0<=k<=hi0: continue
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((int(k),r),np.full((NB,4),np.nan))[m]=v
    for a in O.values(): ff(a)
    def opt(m,s,w=50):
        o=O.get((int(round(sp[m,3]/50)*50-s*w),'call' if s>0 else 'put')); return o if o is not None and np.isfinite(o[m-2:m+8]).all() and o[m+1,0]>5 else None
    N=lambda r:100*r-COST
    if mode=='exp':
        def trig(m,v0=20,W=10,L=3):
            c=sp[m,3]; v=c-sp[m-L,3]; return 1 if c>sp[m-W:m,1].max() and v>=v0 else -1 if c<sp[m-W:m,2].min() and -v>=v0 else 0
        def chain(name,sl=.15,clk=15,end=325,start=11,near=None,rg=None,free=0):
            m=max(start,free); tot=[]
            while m<end:
                s=trig(m); o=opt(m,s) if s else None
                if o is None: m+=1; continue
                if near is not None and (np.nanmax(sp[:m+1,1])-sp[m,3] if s>0 else sp[m,3]-np.nanmin(sp[:m+1,2]))>near: m+=1; continue
                if rg is not None and (np.nanmax(sp[max(0,m-60):m+1,1])-np.nanmin(sp[max(0,m-60):m+1,2]))/o[m+1,0]<rg: m+=1; continue
                r,q=exX(o,sp,m+1,s,sl,clk); put(name,d,m,s,N(r)); tot.append(N(r)); m=max(m+1,q+1)
            return tot,m
        t,fr=chain('base')
        for c in (30,45,90): chain(f'C{c}',clk=c)
        for x in (20,25,35): chain(f'F{x}',sl=x/100)
        for x in (10,25,40): chain(f'D{x}',near=x)
        for x in (.5,.75,1.): chain(f'G{x}',rg=x)
        for nm,e in (('14:55',340),('15:05',350),('15:15',360)): chain('B'+nm,start=325,end=e,free=fr)
        for _ in range(30):
            m=int(rng.integers(11,325)); s=(1,-1)[rng.integers(2)]; o=opt(m,s)
            if o is not None:
                b0=exX(o,sp,m+1,s)[0]; put('rnd',d,m,s,N(b0))
                for c in (30,45,90): put(f'rndC{c}',d,m,s,100*(exX(o,sp,m+1,s,.15,c)[0]-b0))
                for x in (20,25,35): put(f'rndF{x}',d,m,s,100*(exX(o,sp,m+1,s,x/100)[0]-b0))
        for _ in range(12):
            m=int(rng.integers(325,360)); s=(1,-1)[rng.integers(2)]; o=opt(m,s)
            if o is not None: put('rndlate',d,m,s,N(exX(o,sp,m+1,s)[0]))
        k0=int(round(sp[30,3]/50)*50); a,b_=O.get((k0,'call')),O.get((k0,'put'))
        if pv and a is not None and b_ is not None:
            S=a[30,3]+b_[30,3]; r30=np.nanmax(sp[:31,1])-np.nanmin(sp[:31,2])
            DF.append((d,np.sum(t),len(t),abs(sp[0,0]-pv[2])/sp[0,0]*1e4,r30/sp[0,0]*1e4,S/sp[0,0]*1e4,r30/S,(pv[0]-pv[1])/sp[0,0]*1e4,abs(sp[30,3]-sp[0,0])/max(r30,1),t[0] if t else np.nan,np.nanmax(sp[:,1])-np.nanmin(sp[:,2]),abs(sp[365,3]-sp[0,0])))
    else:
        def tr(m,v0): 
            W=20; c=sp[m,3]; v=c-sp[m-20,3]; return 1 if c>sp[m-W:m,1].max() and v>=v0 else -1 if c<sp[m-W:m,2].min() and -v>=v0 else 0
        # E: buy the break itself
        for nm,v0,ext in (('E40',40,0),('E60',60,0),('E40 day extreme',40,1)):
            m=21
            while m<345:
                s=tr(m,v0); o=opt(m,s) if s else None
                if o is None or (ext and (sp[m,1]<np.nanmax(sp[:m,1]) if s>0 else sp[m,2]>np.nanmin(sp[:m,2]))): m+=1; continue
                r,q=exN(o,sp,m+1,s); put(nm,d,m,s,N(r)); m=max(m+1,q+1)
        # pullback book, plain and with refusal of old impulses (c20_9s)
        for nm,mx in (('PB',99),('PB9s',11)):
            arm=None; free=0
            for m in range(21,345):
                c=sp[m,3]; s=tr(m,40)
                if s:
                    if arm is None or arm[0]!=s: arm=[s,sp[m-20,3],c,c,m]
                    else: arm[2]=max(arm[2],c) if s>0 else min(arm[2],c); arm[3]=arm[2]
                    continue
                if arm is None: continue
                if m-arm[4]>15: arm=None; continue
                s=arm[0]; e0=arm[2]; arm[2]=max(e0,c) if s>0 else min(e0,c); arm[3]=min(arm[3],c) if s>0 else max(arm[3],c)
                imp=abs(arm[2]-arm[1]); ret=abs(arm[2]-arm[3])
                if imp<=0 or ret<.5*imp: continue
                if ret>.75*imp: arm=None; continue
                if (c-arm[3])*s>=5:
                    age=m-arm[4]; arm=None
                    if m<free or age>mx: continue
                    o=opt(m,s)
                    if o is None: continue
                    r,q=exN(o,sp,m+1,s); put(nm,d,m,s,N(r)); put(nm+' age',d,m,s,age); free=q+1
        for _ in range(10):
            m=int(rng.integers(21,345)); s=(1,-1)[rng.integers(2)]; o=opt(m,s)
            if o is not None: put('rndN',d,m,s,N(exN(o,sp,m+1,s)[0]))
pickle.dump((OUT,DF),open(f'two_{mode}.pkl','wb')); print(mode,{k:len(v) for k,v in OUT.items()})
