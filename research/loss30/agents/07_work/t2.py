"""two years of real option minute bars. exp|norm. Ideas A, C, D, F"""
import sys,os,pickle,numpy as np
from math import log,sqrt,erf
src=open('D:/ApexOptions/research/shadow30/agents/07_work/two.py',encoding='utf-8').read(); head,body=src.split("    N=lambda r:100*r-COST\n")[:2]
head=head.replace("os.chdir('D:/ApexOptions/research/shadow30/agents/07_work')","os.chdir('D:/ApexOptions/research/loss30/agents/07_work')")
Nn=lambda x:.5*(1+erf(x/sqrt(2)))
def bs(s,k,t,v,ce):
    d=(log(s/k)+.5*v*v*t)/(v*sqrt(t)); c=s*Nn(d)-k*Nn(d-v*sqrt(t)); return c if ce else c-s+k
def over(o,sp,k,m,s,dte,w=3):
    ce=s>0; T=lambda i:(dte*1440+375-i)/1440/365; p,x=o[m-w,3],sp[m-w,3]; lo,hi=.005,3.
    if not p>bs(x,k,T(m-w),lo,ce): return np.nan
    for _ in range(30):
        q=(lo+hi)/2; lo,hi=(q,hi) if bs(x,k,T(m-w),q,ce)<p else (lo,q)
    return 100*(o[m,3]/bs(sp[m,3],k,T(m),lo,ce)-1)
new='''    N=lambda r:100*r-COST
    dte=(np.datetime64(EXP[d])-np.datetime64(d)).astype(int); K=lambda m,s,w=50:int(round(sp[m,3]/50)*50-s*w)
    if mode=='exp':
        def trig(m,v0=20,W=10,L=3):
            c=sp[m,3]; v=c-sp[m-L,3]; return 1 if c>sp[m-W:m,1].max() and v>=v0 else -1 if c<sp[m-W:m,2].min() and -v>=v0 else 0
        def cut(o,m,s,r,q,lev,X):
            for n in range(m+1,min(q,364)):
                if (sp[n,3]-lev)*s<=-X: return o[n+1,0]/o[m+1,0]-1,n+1
            return r,q
        def chain(name,w=50,fb=None):
            m=11
            while m<325:
                s=trig(m); o=opt(m,s,w) if s else None
                if o is None: m+=1; continue
                r,q=exX(o,sp,m+1,s)
                if fb is not None: r,q=cut(o,m,s,r,q,sp[m-10:m,1].max() if s>0 else sp[m-10:m,2].min(),fb)
                put(name,d,m,s,N(r),over(o,sp,K(m,s,w),m,s,dte)); m=max(m+1,q+1)
        chain('base'); chain('D+50',100); chain('D+100',150); chain('D-50',0)
        for x in (5,10,15): chain(f'F{x}',50,x)
        for nm,pb,ne in (('C30',.3,0),('C50',.5,0),('C50new',.5,1)):
            arm=None; free=0
            for m in range(11,325):
                c=sp[m,3]; s=trig(m)
                if s and not (ne and arm is not None and arm[0]==s and abs(arm[2]-arm[3])>=pb*abs(arm[2]-arm[1])):
                    if arm is None or arm[0]!=s: arm=[s,sp[m-3,3],c,c,m]
                    else: arm[2]=max(arm[2],c) if s>0 else min(arm[2],c); arm[3]=arm[2]
                    continue
                if arm is None: continue
                if m-arm[4]>15: arm=None; continue
                s=arm[0]; old=arm[2]; hit=(c-old)*s>0
                if not hit: arm[3]=min(arm[3],c) if s>0 else max(arm[3],c)
                imp=abs(old-arm[1]); ret=abs(old-arm[3])
                if imp<=0 or ret<pb*imp:
                    if hit: arm[2]=c; arm[3]=c
                    continue
                if ret>(.9 if ne else .75)*imp: arm=None; continue
                if hit if ne else (c-arm[3])*s>=5:
                    arm=None; o=opt(m,s)
                    if m<free or o is None: continue
                    r,q=exX(o,sp,m+1,s); put(nm,d,m,s,N(r),0.); free=q+1
        for _ in range(30):
            m=int(rng.integers(11,325)); s=(1,-1)[rng.integers(2)]; o=opt(m,s)
            if o is None: continue
            r,q=exX(o,sp,m+1,s); put('rnd',d,m,s,N(r),over(o,sp,K(m,s),m,s,dte)); lev=sp[m,3]
            for x in (5,10,15): put(f'rndF{x}',d,m,s,100*(cut(o,m,s,r,q,lev,x)[0]-r),0.)
            for w in (100,150,0):
                z=opt(m,s,w)
                if z is not None: put(f'rndD{w}',d,m,s,N(exX(z,sp,m+1,s)[0])-N(r),0.)
    else:
        def tr(m,v0): 
            W=20; c=sp[m,3]; v=c-sp[m-20,3]; return 1 if c>sp[m-W:m,1].max() and v>=v0 else -1 if c<sp[m-W:m,2].min() and -v>=v0 else 0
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
                arm=None; o=opt(m,s)
                if m<free or o is None: continue
                r,q=exN(o,sp,m+1,s); put('base',d,m,s,N(r),over(o,sp,K(m,s),m,s,dte),dte); free=q+1
        for _ in range(10):
            m=int(rng.integers(21,345)); s=(1,-1)[rng.integers(2)]; o=opt(m,s)
            if o is not None: put('rnd',d,m,s,N(exN(o,sp,m+1,s)[0]),over(o,sp,K(m,s),m,s,dte),dte)
'''
part=int(sys.argv[2]) if len(sys.argv)>2 else 0
head=head.replace('for d in days:\n    if mode==','for d in (days if not part else days[:len(days)//2] if part==1 else days[len(days)//2:]):\n    if mode==')
assert not part or 'if not part' in head
exec(head+new); pickle.dump(OUT,open(f't2_{mode}{part}.pkl','wb')); print(mode,{k:(len(v),round(np.nanmean([x[3] for x in v]),2)) for k,v in OUT.items()})
