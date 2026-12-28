"""Two earlier years, real one-minute option bars, normal days only: the pullback rule and ideas 1, 2, 4, 6, 7, 8. Buys at the next minute's open, 0.51 % a trade.
Inside a minute the -10 % stop is assumed first. Minute bars flatter anything that acts within a minute or two, so only DIFFERENCES between rules are read."""
import sqlite3,sys,numpy as np,pandas as pd
from math import log,sqrt,erf,exp,pi
sys.path[:0]=['.']
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries")); NB=375; COST=.51
ncdf=lambda x:.5*(1+erf(x/sqrt(2))); npdf=lambda x:exp(-x*x/2)/sqrt(2*pi)
def arr(rows):
    a=np.full((NB,4),np.nan)
    for ts,*v in rows:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: a[m]=v
    for m in range(1,NB):
        if not np.isfinite(a[m,3]): a[m]=a[m-1,3]
    return a
def price(F,K,T,s,c):
    a=s*sqrt(T); d1=(log(F/K)+a*a/2)/a; return F*ncdf(d1)-K*ncdf(d1-a) if c else K*ncdf(a-d1)-F*ncdf(-d1)
def gk(p,F,K,T,c):
    lo,hi=.01,2.
    for _ in range(30):
        m=(lo+hi)/2
        if price(F,K,T,m,c)<p: lo=m
        else: hi=m
    v=m; a=v*sqrt(T); d1=(log(F/K)+a*a/2)/a; pdf=npdf(d1); return dict(delta=ncdf(d1) if c else ncdf(d1)-1,gamma=pdf/(F*a),theta=-(F*pdf*v)/(2*sqrt(T))/365/375,ltp=p,K=K)
days=[d for (d,) in con.execute("select distinct substr(ts,1,10) from bars where kind='opt' and interval='1minute'") if d<'2026-10-17']; days.sort()
SET=[('base','',{})]+[('1 slow',str(m),dict(mins=m)) for m in(10,20,30)]+[('2 room',str(k),dict(room=k)) for k in(.75,1.,1.25)]+[('4 strike',s,dict(st=s)) for s in('0.46','nearest','one in')]+[('6 two','slow20+room1',dict(mins=20,room=1.))]+[('7 ask again','room %dm'%w,dict(room=1.,wait=w)) for w in(2,5,10)]+[('8 opposite',s,dict(opp=s)) for s in('structure','t28 exits')]
RL,RG=100.,.618; out=[]; pr={}; Pd=None
for day in days:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(day+" 09:15",day+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    H,L,C=sp[:,1],sp[:,2],sp[:,3]; prev,Pd=Pd,(np.nanmax(H[:360]),np.nanmin(L[:360]),C[359]); e=EXP[day]; dte=(pd.Timestamp(e)-pd.Timestamp(day)).days
    if dte==0 or prev is None: continue
    cache={}
    def opt(K,rr):
        if (K,rr) not in cache:
            r=con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(e,float(K),'call' if rr>0 else 'put',day+" 09:15",day+" 15:30")).fetchall(); cache[(K,rr)]=arr(r) if len(r)>200 else None
        return cache[(K,rr)]
    T=lambda m:max((pd.Timestamp(e+' 15:30')-pd.Timestamp(day+' 09:15')).total_seconds()-m*60-60,60)/(365*86400)
    # signals: one per impulse; range mode as the engine
    sig=[]; done=None; hi=lo=th=tl=None; rm=False
    for m in range(NB):
        ne=False
        if hi is None or H[m]>hi: ne=hi is not None; hi,th=H[m],m
        if lo is None or L[m]<lo: ne=ne or lo is not None; lo,tl=L[m],m
        if ne: rm=False
        leg=hi-lo; gv=((hi-C[m])/leg if th>tl else (C[m]-lo)/leg) if leg>0 else 0
        if not rm and leg>=RL and gv>=RG: rm=True
        if m<10 or m>=330 or rm: continue
        a=max(0,m-44); wh,wl=H[a:m+1],L[a:m+1]; ih,il=a+int(np.argmax(wh)),a+int(np.argmin(wl)); rng=wh.max()-wl.min()
        if rng<60 or ih==il: continue
        d=1 if ih>il else -1; x=ih if d>0 else il; px=wh.max() if d>0 else wl.min(); o_=wl.min() if d>0 else wh.max()
        if m<=x: continue
        ex=L[x+1:m+1].min() if d>0 else H[x+1:m+1].max(); fm=(px-ex)*d/rng; f=(px-C[m])*d/rng
        if fm>.80 or not .5<=f<=.78 or done==(d,x): continue
        done=(d,x); sig.append(dict(m=m,d=d,o=o_,px=px,rng=rng,mins=abs(ih-il)))
    def side(rr,m):
        A=round(C[m]/50)*50; z=[]
        for q in range(-4,5):
            o=opt(A+50*q,rr)
            if o is not None and 20<=o[m,3]<=600: z.append(gk(o[m,3],C[m],A+50*q,T(m),rr>0))
        return z
    def band(rr,m):
        lo_,hi_=(.52,.70) if dte>=3 else (.60,.80); z=side(rr,m); q=[y for y in z if lo_<=abs(y['delta'])<=hi_] or [y for y in z if abs(y['delta'])>=lo_]; return min(q,key=lambda y:abs(y['delta'])) if q else None
    def room(y,m,k): need=.10*y['ltp']-y['theta']*15; a,b=.5*y['gamma'],abs(y['delta']); a0=max(0,m-14); return (-b+sqrt(b*b+4*a*need))/(2*a)>k*max(1,H[a0:m+1].max()-L[a0:m+1].min())
    def lev(m,d):
        s=C[m]; c=round(s/100)*100; z=list(prev)+[H[:m+1].max(),L[:m+1].min(),H[:min(m+1,45)].max(),L[:min(m+1,45)].min()]+[c+q*100 for q in(-2,-1,0,1,2)]; return sorted([x for x in z if (x-s)*d>=5],key=lambda x:(x-s)*d)
    def sell(o,m,d,stop,tgt,lv,plain=False):     # bought at the open of m
        en=o[m,0]; best=C[m-1]; pk=0; arm=False; bp=en; fl=None
        if not en>5: return None
        for j in range(m,345):
            if o[j,2]<=en*.9: return j,100*(min(en*.9,o[j,0]) if j>m else en*.9)/en-100-COST,'STOP -10'
            s=C[j]; best=max(best,H[j]) if d>0 else min(best,L[j]); w=None
            if (s-stop)*d<=0: w='STOP origin'
            elif (s-tgt)*d>=0: w='TARGET'
            elif not plain:
                for l in lv:
                    gg=(best-l)*d
                    if -5<=gg<=5:
                        if (best-s)*d>=10: w='BOOK'
                        break
                    if gg<-5: break
                if not w:
                    r=100*(o[j,3]/en-1); pk=max(pk,r); bp=max(bp,o[j,3]); arm=arm or r>=18
                    if pk>=20: fl=max(fl or -99,.8*pk)
                    if fl is not None and r<=fl: w='GAIN TRAIL'
                    elif arm and o[j,3]<=.9*bp: w='LOCK'
            if w: return j,100*o[min(j+1,NB-1),0]/en-100-COST,w
        return 345,100*o[345,0]/en-100-COST,'TIME'
    picks=[(s,band(s['d'],s['m'])) for s in sig]
    for idea,name,o in SET:
        free=0
        for s,y in picks:
            m,d=s['m'],s['d']
            if m<free or not y: continue
            if o.get('opp') and s['mins']<20:
                q=band(-d,m)
                if q:
                    x=sell(opt(q['K'],-d),m+1,-d,s['px'],s['o'],lev(m,-d),o['opp']=='structure')
                    if x: out.append((idea,name,day,m,'opp',x[1],x[2],x[0],s['mins'],dte))
            if o.get('mins') and s['mins']<o['mins']: continue
            tag='std'; k=y['K']
            if o.get('room') and room(y,m,o['room']):
                if not o.get('wait'): continue
                hit=None
                for j in range(m+1,min(m+o['wait'],329)+1):
                    f=(s['px']-C[j])*d/s['rng']; ex=L[m:j+1].min() if d>0 else H[m:j+1].max()
                    if f<0 or (s['px']-ex)*d/s['rng']>.8: break
                    if .5<=f<=.78 and not room(gk(opt(k,d)[j,3],C[j],k,T(j),d>0),j,o['room']): hit=j; break
                if hit is None: continue
                m=hit; tag='late'
            if o.get('st'):
                z=side(d,m)
                if o['st']=='0.46': z=[v for v in z if .42<=abs(v['delta'])<=.52]; z=min(z,key=lambda v:abs(abs(v['delta'])-.46)) if z else None
                elif o['st']=='nearest': z=min(z,key=lambda v:abs(v['K']-C[m]))
                else: z=next((v for v in z if v['K']==k-50*d),None)
                if z: k=z['K']
            x=sell(opt(k,d),m+1,d,s['o'],s['px']+d*s['rng'],lev(m,d))
            if x: free=x[0]; out.append((idea,name,day,m,tag,x[1],x[2],x[0],s['mins'],dte))
O=pd.DataFrame(out,columns='idea setting day m side cost why j mins dte'.split()); O.to_csv('two.csv',index=False)
b=O[O.idea=='base']; print('days',b.day.nunique(),'trades',len(b),'lost',(b.cost<=0).sum(),'avg',b.cost.mean().round(2)); print(O.groupby(['idea','setting',O.side.isin(['opp','late'])]).cost.agg(['size','mean','sum',lambda v:(v<=0).sum()]).round(2).to_string())
