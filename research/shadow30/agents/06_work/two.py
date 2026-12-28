import numpy as np,pandas as pd
src=open("D:/ApexOptions/research/live23dec/N/orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src)
rng=np.random.default_rng(6)
CU=dict(be1=4.5,fl1=.5,be2=8.,fl2=2.,stall=2,slock=.55); T8=dict(arm=8.,keep=.7)
S={'base':{},'ts':dict(ts=4),'mh15':dict(mh=15),'tt8':T8,'st20':dict(trail=20.),'cushion':CU,'tt8+mh15':dict(T8,mh=15),'tt8+ts':dict(T8,ts=4),'tt8+mh15+ts':dict(T8,mh=15,ts=4)}
F={'f10/7':((10,7),{}),'f15/7':((15,7),{}),'f20/10':((20,10),{}),'ftrail':((999,7),T8),'f10/7c':((10,7),CU)}
def ex(o,sp,q,d,kind,p,pb=None,lv=(),exp=False,fil=None,mh=None):
    """bought at the open of minute q. Hard stop first inside a minute, then target; everything else on the minute's close. Returns net %, last minute, why"""
    P=dict(arm=20.,keep=.8,trail=12.); P.update(p); e=o[q,0]; hs=fil[1] if fil else 10.; tg=fil[0] if fil else None
    s0=sp[q,0]; best=s0; pk=0.; pkm=q; fl=-99.; mx=e; bc=0.; m=q
    while True:
        if m>=345: return 100*(o[345,0]/e-1)-COST,m,'T'
        O,H,L,C=o[m]
        if L<=e*(1-hs/100): return 100*(min(e*(1-hs/100),O)/e-1)-COST,m,'STOP'
        if tg and H>=e*(1+tg/100): return tg-COST,m,'TGT'
        out=None; s=sp[m,3]; best=max(best,sp[m,1]) if d>0 else min(best,sp[m,2])
        if not fil:
            if kind=='pb':
                if (s-pb[0])*d<=0: out='ORIG'
                elif (s-pb[1]-d*pb[2])*d>=0: out='TARGET'
            elif kind=='ret' and (best-s)*d>=P['trail']: out='SPTR'
            if not out:
                for l in lv:
                    g=(best-l)*d
                    if -5<=g<=5:
                        if (best-s)*d>=10: out='BOOK'
                        break
                    if g<-5: break
        g=100*(C/e-1); bc=max(bc,100*(H/e-1)); mx=max(mx,C)
        if g>pk: pk=g; pkm=m
        if p.get('be1'):
            if pk>=p['be1']: fl=max(fl,p['fl1'])
            if pk>=p['be2']:
                fl=max(fl,p['fl2'])
                if m-pkm>=p['stall']: fl=max(fl,pk*p['slock'])
        if pk>=P['arm']: fl=max(fl,pk*P['keep'])
        if pk>=25: fl=max(fl,pk*.7)
        n=m-q+1
        if g<=fl: out=out or 'TRAIL'
        elif mx>=e*1.18 and C<=mx*.9: out=out or 'LOCK'
        if P.get('ts') and n>=P['ts'] and bc<2: out=out or 'TS'
        if exp and not mh and n>=10: out=out or 'T10'
        if P.get('mh') and n>=P['mh']: out=out or 'MH'
        if mh and n>=mh: out=out or 'MH'
        if out: return 100*(o[m+1,0]/e-1)-COST,m,out
        m+=1
R=[];nd=0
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
    def lvls(m,d):
        s=sp[m,3]; x=[sp[:m+1,1].max(),sp[:m+1,2].min()]+[100*(int(s//100)+j) for j in(-2,-1,0,1,2,3)]
        return sorted([l for l in x if (l-s)*d>=5],key=lambda l:(l-s)*d)
    done=set(); busy=-1; fb=-1; arm=None; sw=None
    def flags(m,d):
        a=max(0,m-45); return (sp[m,3]-sp[a,0])*d>0,(sp[m,3]-sp[0,0])*d>0
    for m in range(12,330):
        c=sp[m,3]; hit=False
        if not exp:
            a=max(0,m-44); hh,ll=sp[a:m+1,1],sp[a:m+1,2]; ih,il=int(np.argmax(hh)),int(np.argmin(ll)); hi,lo=hh[ih],ll[il]; r=hi-lo; d=1 if ih>il else -1 if il>ih else 0
            if r>=60 and d:
                e=hi if d>0 else lo; ie=a+(ih if d>0 else il); key=(d,ie)
                if m>ie and key not in done:
                    f=(e-c)*d/r; dp=(e-(sp[ie+1:m+1,2].min() if d>0 else sp[ie+1:m+1,1].max()))*d/r
                    if .5<=f<=.78 and dp<=.8 and m>busy:
                        o=opt(m,d)
                        if o is not None:
                            done.add(key); hit=True; pb=((lo if d>0 else hi),e,r); lv=lvls(m,d); w=dict(day=day,exp=exp,kind='pb',m=m,d=d); w['t45'],w['t0']=flags(m,d)
                            for nm,p in S.items(): w[nm],j,y=ex(o,sp,m+1,d,'pb',p,pb,lv); 
                            n,j,y=ex(o,sp,m+1,d,'pb',{},pb,lv); busy=j; w['why']=y
                            if y in('STOP','ORIG') and j+2<330:
                                o2=opt(j+1,-d)
                                if o2 is not None: w['rev']=ex(o2,sp,j+2,-d,'x',dict(arm=999),fil=(20,10),mh=30)[0]; w['orig']=(sp[j+1,3]-pb[0])*d<=0
                                z=[]
                                for _ in range(6):
                                    q=int(rng.integers(15,325)); u=int(rng.choice([-1,1])); o2=opt(q,u)
                                    if o2 is not None: z.append(ex(o2,sp,q+1,u,'x',dict(arm=999),fil=(20,10),mh=30)[0])
                                w['ctl']=np.mean(z) if z else np.nan
                            R.append(w)
        # 12-minute break and retest: expiry entry, or normal-day filler
        H,L=sp[m-12:m,1].max(),sp[m-12:m,2].min()
        if arm:
            d,l,t,x=arm; rel=(c-l)*d; far=((sp[m,1] if d>0 else sp[m,2])-l)*d; back=((sp[m,2] if d>0 else sp[m,1])-l)*d
            if back<-3 or m-t>5: arm=None
            elif x and back<=2:
                arm=None
                if not hit and m>max(busy,fb):
                    o=opt(m,d)
                    if o is not None:
                        w=dict(day=day,exp=exp,kind='ret' if exp else 'fill',m=m,d=d); w['t45'],w['t0']=flags(m,d); lv=lvls(m,d)
                        if exp:
                            for nm,p in S.items(): w[nm],j,y=ex(o,sp,m+1,d,'ret',p,None,lv,True)
                            _,j,y=ex(o,sp,m+1,d,'ret',{},None,lv,True); busy=j
                        else:
                            for nm,(b,p) in F.items(): w[nm],j,y=ex(o,sp,m+1,d,'fill',dict(arm=999,**{}) if not p else p,fil=b)
                            _,j,y=ex(o,sp,m+1,d,'fill',dict(arm=999),fil=(10,7)); fb=j
                        w['why']=y; R.append(w); sw=(d,(sp[m+1:j+1,1].max() if d>0 else sp[m+1:j+1,2].min()))
            elif far>=5: arm=(d,l,t,True)
        elif c>H or c<L:
            d=1 if c>H else -1
            if not(sw and sw[0]==d and (c-sw[1])*d<=0): arm=(d,H if d>0 else L,m,((c-(H if d>0 else L))*d)>=5)
    O.clear()
R=pd.DataFrame(R); R.to_pickle('two.pkl'); print(nd,len(R)); print(R.groupby('kind').size())
