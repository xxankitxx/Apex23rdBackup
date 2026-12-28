# Leader (expiry base + normal pullback), futures push and burst stand-ins over two years, with sale minute. arg = first half / second half
import sys, os, types, pickle, numpy as np
half=int(sys.argv[1]); os.chdir('D:/ApexOptions/research/live23dec/N'); src=open('orb_grid.py',encoding='utf-8').read().split('RULES=')[0]; exec(src)
t=open('D:/ApexOptions/research/shadow30/agents/07_work/two.py',encoding='utf-8').read(); exec(t[t.index('def exX'):t.index('X=[d for d')])
R=[]; ds=[d for d in days if d<'2026-10-17']; ds=ds[:len(ds)//2] if half==0 else ds[len(ds)//2:]
for d in ds:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); e=EXP[d]==d; O={}; c=sp[:,3]
    def opt(m,s,w=0):
        k=(int(round(c[m]/50)*50-s*w),'call' if s>0 else 'put')
        if k not in O:
            a=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(EXP[d],float(k[0]),k[1],d+" 09:15",d+" 15:30"))); O[k]=ff(a) if np.isfinite(a[:,3]).sum()>200 else None
        o=O[k]; return o if o is not None and np.isfinite(o[m-2:m+8]).all() and o[m+1,0]>5 else None
    A=lambda n,m,q,r:R.append((n,d,(m+1)*60,(q+1)*60,100*r-COST))
    if e:
        m=11
        while m<325:
            v=c[m]-c[m-3]; s=1 if c[m]>sp[m-10:m,1].max() and v>=20 else -1 if c[m]<sp[m-10:m,2].min() and -v>=20 else 0; o=opt(m,s,50) if s else None
            if o is None: m+=1; continue
            r,q=exX(o,sp,m+1,s); A('Leader',m,q,r); m=max(m+1,q+1)
    else:
        arm=None; free=0
        for m in range(21,345):
            v=c[m]-c[m-20]; s=1 if c[m]>sp[m-20:m,1].max() and v>=40 else -1 if c[m]<sp[m-20:m,2].min() and -v>=40 else 0; x=c[m]
            if s:
                if arm is None or arm[0]!=s: arm=[s,c[m-20],x,x,m]
                else: arm[2]=max(arm[2],x) if s>0 else min(arm[2],x); arm[3]=arm[2]
                continue
            if arm is None: continue
            if m-arm[4]>15: arm=None; continue
            s=arm[0]; e0=arm[2]; arm[2]=max(e0,x) if s>0 else min(e0,x); arm[3]=min(arm[3],x) if s>0 else max(arm[3],x); imp=abs(arm[2]-arm[1]); ret=abs(arm[2]-arm[3])
            if imp<=0 or ret<.5*imp: continue
            if ret>.75*imp: arm=None; continue
            if (x-arm[3])*s>=5:
                arm=None
                if m<free: continue
                o=opt(m,s,50)
                if o is None: continue
                r,q=exN(o,sp,m+1,s); A('Leader',m,q,r); free=q+1
    m=30
    while m<(330 if e else 360):
        mv=c[m]-c[m-1]; s=1 if mv>0 else -1; o=opt(m,s) if abs(mv)>=15 else None
        if o is None: m+=1; continue
        b=0.; q=m+1
        while q<369:
            x=(c[q]-c[m])*s; b=max(b,x)
            if x<=(b-12 if b>=12 else -12): break
            q+=1
        A('futures',m,q,o[min(q+1,374),0]/o[m+1,0]-1); m=q+1
    free=-1
    for m in range(5,340):
        mv=c[m]-c[m-1]
        if abs(mv)<20 or m<free or m+16>=370: continue
        s=1 if mv>0 else -1; o=opt(m,s)
        if o is None: continue
        w=np.flatnonzero(o[m+1:m+16,2]<=o[m+1,0]*.85); q=m+1+(w[0] if len(w) else 15); A('burst',m,q,-.15 if len(w) else o[m+16,0]/o[m+1,0]-1); free=m+16
pickle.dump((R,ds),open(f'D:/ApexOptions/research/loss30/agents/21_work/y{half}.pkl','wb')); print(half,len(ds),len(R))
