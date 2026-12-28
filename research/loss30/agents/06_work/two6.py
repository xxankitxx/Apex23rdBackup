"""Two years, minute bars: fillers and expiry retests (idea 1,2,3,6,8), pullback exit (7), failed retest book (5), entries with real facts."""
import os; import numpy as np,pandas as pd
os.chdir('D:/ApexOptions/research/live23dec/N'); src=open('orb_grid.py',encoding='utf-8').read().split("RULES=")[0]; exec(src)
W='D:/ApexOptions/research/loss30/agents/06_work/'; rng=np.random.default_rng(6)
def ex(o,sp,q,d,tg=None,hs=10.,arm=None,keep=.8,mh=None,ltr=None,lost=None,pb=None,old=None):
    e=o[q,0]; best=sp[q,0]; pk=0.; mx=e; fl=-99.; m=q
    while True:
        if m>=345: return 100*(o[345,0]/e-1)-COST,345
        O,H,Lo,C=o[m]
        if Lo<=e*(1-hs/100): return 100*(min(e*(1-hs/100),O)/e-1)-COST,m
        if tg and H>=e*(1+tg/100): return tg-COST,m
        s=sp[m,3]; best=max(best,sp[m,1]) if d>0 else min(best,sp[m,2]); out=False
        if ltr and (best-s)*d>=ltr: out=True
        if lost is not None and (s-lost)*d<=0: out=True
        if pb and ((s-pb[0])*d<=0 or (s-pb[1]-d*pb[2])*d>=0): out=True
        if old and (best-old[0])*d>=-3 and (best-s)*d>=old[1]: out=True
        g=100*(C/e-1); pk=max(pk,g); mx=max(mx,C)
        if arm and pk>=arm: fl=max(fl,pk*keep)
        if arm and pk>=25: fl=max(fl,pk*.7)
        if g<=fl or (mx>=e*1.18 and C<=mx*.9): out=True
        if mh and m-q+1>=mh: out=True
        if out: return 100*(o[m+1,0]/e-1)-COST,m
        m+=1
R=[]; nd=0
for day in days:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(day+" 09:15",day+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); nd+=1; O={}; exp=EXP[day]==day
    def opt(m,d):
        k=(float(round(sp[m,3]/50)*50),'call' if d>0 else 'put')
        if k not in O:
            a=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(EXP[day],k[0],k[1],day+" 09:15",day+" 15:30")))
            O[k]=ff(a) if np.isfinite(a[:,3]).sum()>200 else None
        o=O[k]; return o if o is not None and np.isfinite(o[m+1,0]) and o[m+1,0]>5 else None
    done=set(); busy=-1; fb=-1; b5=-1; arm=None; lastbrk={1:-999,-1:-999}
    for m in range(12,328):
        c=sp[m,3]
        if not exp:
            a=max(0,m-44); hh,ll=sp[a:m+1,1],sp[a:m+1,2]; ih,il=int(np.argmax(hh)),int(np.argmin(ll)); hi,lo=hh[ih],ll[il]; r=hi-lo; d=1 if ih>il else -1 if il>ih else 0
            if r>=60 and d:
                e=hi if d>0 else lo; ie=a+(ih if d>0 else il); key=(d,ie)
                if m>ie and key not in done and .5<=(e-c)*d/r<=.78 and m>busy:
                    o=opt(m,d)
                    if o is not None:
                        done.add(key); w=dict(day=day,exp=exp,kind='pb',m=m,d=d); P=((lo if d>0 else hi),e,r)
                        for nm,kw in dict(base={},old8=dict(old=(e,8)),old12=dict(old=(e,12)),old16=dict(old=(e,16))).items(): w[nm],j=ex(o,sp,m+1,d,arm=20.,pb=P,**kw); busy=j if nm=='base' else busy
                        R.append(w)
        H,L=sp[m-12:m,1].max(),sp[m-12:m,2].min(); opp=dict(lastbrk)
        if c>H: lastbrk[1]=m
        if c<L: lastbrk[-1]=m
        if arm:
            d,l,t,x,run=arm; far=((sp[m,1] if d>0 else sp[m,2])-l)*d; back=((sp[m,2] if d>0 else sp[m,1])-l)*d; run=max(run,far); arm=(d,l,t,x,run)
            if back<-3 or m-t>5:
                if back<-3 and x and m>b5:                      # idea 5: the level failed after a real run: the other side
                    o=opt(m,-d)
                    if o is not None:
                        w=dict(day=day,exp=exp,kind='fail',m=m,d=-d,run=run)
                        w['f20_10'],j=ex(o,sp,m+1,-d,tg=20.,hs=10.,mh=30); w['f10_7'],_=ex(o,sp,m+1,-d,tg=10.,hs=7.); w['ftrail'],_=ex(o,sp,m+1,-d,hs=7.,arm=8.,keep=.7); b5=j
                        z=[]
                        for _ in range(4):
                            q=int(rng.integers(15,325)); u=int(rng.choice([-1,1])); o2=opt(q,u)
                            if o2 is not None: z.append((ex(o2,sp,q+1,u,tg=20.,hs=10.,mh=30)[0],ex(o2,sp,q+1,u,tg=10.,hs=7.)[0],ex(o2,sp,q+1,u,hs=7.,arm=8.,keep=.7)[0]))
                        if z: w['c20_10'],w['c10_7'],w['ctrail']=np.mean(z,0)
                        R.append(w)
                arm=None
            elif x and back<=2:
                arm=None
                if m>max(busy,fb):
                    o=opt(m,d)
                    if o is not None:
                        w=dict(day=day,exp=exp,kind='ret' if exp else 'fill',m=m,d=d,run=run,opp=m-opp[-d]); p=o[m+1,0]
                        av=o[max(0,m-9):m+1,3]; w['stretch']=100*(p/np.nanmean(av)-1); w['brk']=100*((p-.5*(sp[m,3]-sp[t,3])*d)/o[t,3]-1)
                        kw=dict(arm=20.,ltr=12.,mh=10) if exp else dict(tg=10.,hs=7.)
                        w['base'],j=ex(o,sp,m+1,d,**kw); fb=j
                        for v in (5,10,15): w[f'lost{v}'],_=ex(o,sp,m+1,d,lost=l-d*v,**kw)
                        R.append(w)
            elif far>=5: arm=(d,l,t,True,run)
        elif c>H or c<L:
            d=1 if c>H else -1; l=H if d>0 else L; arm=(d,l,m,(c-l)*d>=5,(c-l)*d)
R=pd.DataFrame(R); R.to_pickle(W+'two6.pkl'); print(nd,R.groupby('kind').size().to_dict())
D=sorted(R.day.unique()); hd=D[len(D)//2]
def bs(x,c):   # mean per trade, range by day
    g=x.groupby('day')[c].agg(['sum','size']).values; q=rng.integers(0,len(g),(2000,len(g))); s=g[q].sum(1); v=s[:,0]/s[:,1]; return '%+.2f (%+.2f to %+.2f) n=%d lost=%d halves %+.2f %+.2f'%(x[c].mean(),*np.percentile(v,[5,95]),len(x),(x[c]<=0).sum(),x[x.day<hd][c].mean(),x[x.day>=hd][c].mean())
for k in ('fill','ret'):
    x=R[R.kind==k]; print('\n',k,'base',bs(x,'base'))
    print(' stretch fifths',x.groupby(pd.qcut(x.stretch,5,labels=False)).base.mean().round(2).tolist(),x.stretch.quantile([.2,.4,.6,.8]).round(1).tolist())
    for v in ((6,9,12) if k=='fill' else (15,20,30)): print(' stretch refused >',v,bs(x[x.stretch>v],'base'),'| kept',round(x[~(x.stretch>v)].base.mean(),2))
    for v in (0,1,3): print(' break price refused >',v,bs(x[x.brk>v],'base'),'| kept',round(x[~(x.brk>v)].base.mean(),2))
    for v in (8,12,16): print(' run refused <',v,bs(x[x.run<v],'base'),'| kept',round(x[~(x.run<v)].base.mean(),2))
    for v in (15,30,45): print(' chop refused <',v,bs(x[x.opp<v],'base'),'| kept',round(x[~(x.opp<v)].base.mean(),2))
    for v in (5,10,15): x=x.assign(q=x[f'lost{v}']-x.base); print(' level lost',v,'change',bs(x,'q'),'winners lost',((x.base>0)&(x[f'lost{v}']<=0)).sum(),'losers saved',((x.base<=0)&(x[f'lost{v}']>0)).sum())
x=R[R.kind=='pb']; print('\n pb base',bs(x,'base'))
for v in (8,12,16): x=x.assign(q=x[f'old{v}']-x.base); print(' old extreme',v,'change',bs(x,'q'),'winners lost',((x.base>0)&(x[f'old{v}']<=0)).sum(),'losers saved',((x.base<=0)&(x[f'old{v}']>0)).sum())
for e in (False,True):
    x=R[(R.kind=='fail')&(R.exp==e)]; print('\n failed retest, expiry day' if e else '\n failed retest, other days')
    for a,c in (('f20_10','c20_10'),('f10_7','c10_7'),('ftrail','ctrail')): print(' ',a,bs(x,a),'| random',round(x[c].mean(),2))
