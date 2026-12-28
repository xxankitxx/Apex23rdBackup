"""Expiry days: the 12-minute retest, swing rule and re-entry rule replayed second by second with other entry checks."""
from lib import *
R=g[g.exp&(g.day>='2026-10-29')]; CUT=(14*60+45-540)*60; F5=6*3600; out=[]; miss={}
SET=[('base','',{})]+[('3 not at high',str(p),dict(high=p)) for p in(1.,2.,4.)]+[('5 lag strike',s,dict(st=s)) for s in('lag','nearest','two in')]+[('2 room',str(k),dict(room=k)) for k in(.75,1.,1.25)]+[('6 two','room1+high2',dict(room=1.,high=2.))]+[('7 ask again','high %dm'%w,dict(high=2.,wait=w*60)) for w in(2,5,10)]
def lag(M,x,F,i):       # % the ask is below what the last 60 s of the forward justify
    y=M.gr(x['k'],x['K'],'CE' if x['delta']>0 else 'PE',i-60)
    if not y: return None
    m0=M.mid(x['k'],i-60); dF=F-M.fwd(i-60); v=m0+y['delta']*dF+.5*y['gamma']*dF*dF+y['theta']; return 100*(v-x['ask'])/x['ask']
for day in sorted(R.day.unique()):
    M=Day2(day); D=M.D; S=D.spot
    w=pd.Series(S).where(np.arange(len(S))>=900); HI=w.rolling(720,min_periods=540).max().shift(1).values; LO=w.rolling(720,min_periods=540).min().shift(1).values
    for idea,name,o in SET:
        i=1500; rt=None; sw=None; re_=None; q=None
        while i<CUT:
            i+=1; sp=S[i]
            if not(HI[i]==HI[i]): continue
            fire=False
            if q:                                   # a refused setup waiting to clear
                if i>q['end'] or (sp-q['L'])*q['d']<-3: q=None
                elif (sp-q['L'])*q['d']<=2:
                    x=q['x']
                    if not M.high(x['k'],i,o['high']): d=q['d']; pick=x; tag='late'; run_=q['run']; q=None; fire=True
            if not fire:
                if rt:
                    rel=(sp-rt['L'])*rt['d']; rt['run']=max(rt['run'],rel)
                    if rel<-3 or i-rt['t']>300: rt=None
                    elif not rt['ext']: rt['ext']=rel>=5; continue
                    elif rel<=2:
                        d,L_,run_=rt['d'],rt['L'],rt['run']; rt=None; rr='CE' if d>0 else 'PE'; pick=M.band(rr,i); tag='std'
                        if not pick: miss[(idea,name)]=miss.get((idea,name),0)+1; continue
                        fire=True
                        if o.get('st'):
                            z=[y for y in M.side(rr,i) if 0<=(S[i]-y['K'])*d+25 and abs(y['K']-S[i])<=125]; z=sorted(z,key=lambda y:abs(y['K']-S[i]))
                            if o['st']=='lag':
                                F=M.fwd(i); z=[y for y in z if abs(y['delta'])>=.52]; b=lag(M,pick,F,i)
                                for y in z:
                                    l=lag(M,y,F,i)
                                    if b is not None and l is not None and l>b: pick,b=y,l
                            else:
                                n=0 if o['st']=='nearest' else 2
                                if len(z)>n: pick=z[n]
                                else: miss[(idea,name)]=miss.get((idea,name),0)+1
                            tag=f"d{abs(pick['delta']):.2f} p{pick['ltp']:.0f}"
                    else: continue
                if not fire:
                    d=1 if sp>HI[i] else -1 if sp<LO[i] else 0
                    if d and not(sw and sw[0]==d and (sp-sw[1])*d<=0): rt=dict(d=d,L=HI[i] if d>0 else LO[i],t=i,ext=False,run=0.)
                    continue
            if re_ and re_['d']==d:                 # re-entry rule
                dt=i-re_['t']
                if dt>1800 or(not re_['tr'] and dt>=600): re_=None
                elif dt<600 and run_<=re_['run']: continue
                elif re_['tr'] and pick['ltp']>=re_['px']:
                    z=[y for y in M.side('CE' if d>0 else 'PE',i) if y['K']==pick['K']+50*d and y['ltp']<re_['px']]
                    if not z: continue
                    pick=z[0]
            if o.get('high') and tag!='late' and M.high(pick['k'],i,o['high']):
                if o.get('wait'): q=dict(end=i+o['wait'],L=L_,d=d,x=pick,run=run_)
                continue
            if o.get('room') and M.room(pick,i,o['room']): continue
            x=run(D,pick['k'],i+1,d,None,levels(M,i+1,d),True,last=F5)
            if not x: continue
            j=x[1]; seg=S[i+1:j+1]; b=(np.nanmax(seg) if d>0 else np.nanmin(seg)); sw=(d,b); why=x[2]
            if why=='TRAIL' and (b-S[i+1])*d<=0: why='STOP'
            re_=dict(t=j,d=d,run=run_,px=D.ltp[pick['k'],j],tr=why in('TRAIL','LOCK','GAIN TRAIL')) if why[:4] in('TRAI','LOCK','GAIN','STOP') else None
            out.append((idea,name,day,f"{day}|R|{'CE' if d>0 else 'PE'}|{i}",tag,i+1,j,x[0],x[3],why,run_,pick['K'])); q=None; i=j
O=pd.DataFrame(out,columns='idea setting day setup side i j cost peak why mins K'.split()); O.to_csv('rrun.csv',index=False); print(miss)
b=O[O.idea=='base']; real=R[R.book=='t28_gap']; m=0
for d,z in real.groupby('day'):
    base=B.day(d).base; t=z.k.values-base; s=b[b.day==d].i.values; m+=sum(np.min(np.abs(s-x))<=5 for x in t if len(s))
print('real',len(real),'rebuilt',len(b),'same trade within 5 s',m,'| avg real',real.cost.mean().round(2),'rebuilt',b.cost.mean().round(2))
O['l30']=O.day>='2026-11-12'; print(O.groupby(['l30','idea','setting',O.side=='late'],dropna=False).cost.agg(['size','mean','sum',lambda v:(v<=0).sum()]).round(2).to_string())
