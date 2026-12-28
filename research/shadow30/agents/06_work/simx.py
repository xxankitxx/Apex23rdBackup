import sys,json; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,bench as B,numpy as np,pandas as pd
from collections import deque
CUSH=dict(be1=4.5,fl1=.5,be2=8.,fl2=2.,stall=120,slock=.55)
BASE=dict(hs=10.,arm=20.,keep=.8,trail=12.,lock=18.,locktr=10.)
X={'base':{},'ts':dict(ts=240),'mh15':dict(mh=900),'tt8':dict(arm=8.,keep=.7),'st20':dict(trail=20.),'cushion':CUSH}
def load(per='T',books=None):
    T=Q.t30() if per=='T' else Q.early(); M=pd.read_pickle('D:/ApexOptions/research/shadow30/agents/06_work/meta.pkl')
    if books is not None: T=T[T.book.isin(books)]
    T=T.merge(M.assign(t_in=M.t_in.round(3)).drop_duplicates(['day','book','t_in']),left_on=['day','book',T.t_in.round(3)],right_on=['day','book','t_in'],how='left',suffixes=('','_m'))
    T['kind']=np.where(T.ep_type.eq('SPOT-RETEST-FILL'),'fill',np.where(T.ep_type.eq('SPOT-PULLBACK'),'pb','ret')); return T
def run(D,r,o,filler=None,i=None,trace=False):
    """r: trade row. o: settings on top of BASE. filler=(target,stop) for the filler bracket. Returns net %, second sold, reason."""
    p=dict(BASE,**o); k=D.ix[B.key(r)]; i=D.sec(r.t_in) if i is None else i; d=1 if r.rr=='CE' else -1
    L,bid,ask,sp=D.ltp[k],D.bid[k],D.ask[k],D.spot; e=r.entry if i==D.sec(r.t_in) else L[i]
    s0=r.spot_in if (i==D.sec(r.t_in) and np.isfinite(r.spot_in or np.nan)) else sp[i]; best=s0; lv=json.loads(r.lv) if isinstance(r.lv,str) else []
    exp=r.expiry==r.day; clock=6*3600-1; mx=-9e9; lk=0.; buf=deque(); tot=0.; pk=0.; pkt=i; floor=None; kind=''; tsb=-9e9; why='END'
    j=i
    while j<B.N-3:
        j+=1; s=sp[j]; px=L[j]; why=None; age=D.age[k,j]
        if np.isfinite(s):
            best=max(best,s) if d>0 else min(best,s)
            if filler is None:
                if r.kind=='pb':
                    if (s-r.origin)*d<=0: why='STOPo'
                    elif (s-(r.ext_px+d*r.rng))*d>=0: why='TARGET'
                elif (best-s)*d>=p['trail']: why='TRAILs'
                if why is None:
                    for l,_ in lv:
                        g=(best-l)*d
                        if -5<=g<=5:
                            if (best-s)*d>=10: why='BOOK'
                            break
                        if g<-5: break
        if why is None and px>0 and not age>5:
            q=100*(px/e-1)
            if filler and q>=filler[0]: why='TGT'
            elif filler and q<=-filler[1]: why='STOPf'
            elif q<=-p['hs']: why='STOP'
            elif p.get('ts'):
                tsb=max(tsb,q)
                if j-i>=p['ts'] and tsb<2: why='TIMEts'
            buf.append((j,px)); tot+=px
            while buf[0][0]<j-30: tot-=buf.popleft()[1]
            g=100*(tot/len(buf)/e-1)
            if g>pk+1e-4: pk=g; pkt=j
            c=[]
            if p.get('be1'):
                if pk>=p['be1']: c.append((p['fl1'],'CUSH'))
                if pk>=p['be2']:
                    c.append((p['fl2'],'BE'))
                    if j-pkt>=p['stall']: c.append((pk*p['slock'],'STALL'))
            if pk>=p['arm']: c.append((pk*p['keep'],'TRAILg'))
            if pk>=25: c.append((pk*.7,'RUN'))
            if c:
                m=max(c)
                if floor is None or m[0]>floor: floor,kind=m
            if why is None and floor is not None and g<=floor: why=kind
            mx=max(mx,px)
            if why is None and mx>=e*(1+p['lock']/100) and px<=mx*(1-p['locktr']/100): why='LOCK'
        if why is None:
            if exp and j-i>=600: why='TIME10'
            elif p.get('mh') and j-i>=p['mh']: why='TIMEmh'
            elif j>=21600: why='TIME15'
        if why: break
    s=min(j+1,B.N-2)
    while s<B.N-2 and not bid[s]>0: s+=1
    a=ask[i] 
    return (bid[s]/a-1)*100-B.FEES,s,why
