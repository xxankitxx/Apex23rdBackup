"""t28 exits rebuilt on the one-second tape. run(D,k,i,d,kind,pb,lv,dte0) -> net %, second sold, reason, best bid %."""
import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import json,numpy as np,pandas as pd,bench as B,bench30 as Q
def run(D,k,i,d,pb=None,lv=(),dte0=False,trail=12.,last=6*3600,plain=False):
    L=D.ltp[k]; A=D.age[k]; S=D.spot; e=L[i]; ask=D.ask[k,i]
    if not (e>0 and ask>0): return None
    best=S[i]; bp=e; armed=False; pk=0.; floor=None; buf=[]; s0=S[i]; why=None
    if pb: stop=pb['origin']; tgt=pb['ext_px']+d*pb['rng']
    last=min(last,i+600 if dte0 else last)
    j=i
    while j<last:
        j+=1; sp=S[j]
        if not sp==sp: continue
        best=max(best,sp) if d>0 else min(best,sp)
        if pb:
            if (sp-stop)*d<=0: why='STOP origin'
            elif (sp-tgt)*d>=0: why='TARGET'
        elif (best-sp)*d>=trail: why='TRAIL'
        if why: break
        for l,_ in (() if plain else lv):
            g=(best-l)*d
            if -5<=g<=5:
                if (best-sp)*d>=10: why='BOOK'
                break
            if g<-5: break
        if why: break
        px=L[j]
        if not (px>0) or A[j]>5: continue
        r=100*(px/e-1)
        if r<=-10: why='STOP -10'; break
        if plain: continue
        buf.append((j,px))
        while buf[0][0]<j-30: buf.pop(0)
        g=100*(sum(x[1] for x in buf)/len(buf)/e-1); pk=max(pk,g)
        if pk>=20: floor=max(floor or -99,pk*.8)
        if floor is not None and g<=floor: why='GAIN TRAIL'; break
        bp=max(bp,px); armed=armed or r>=18
        if armed and px<=round(bp*.9,2): why='LOCK'; break
    if why is None: why='TIME'
    s=j+1
    while s<B.N-1 and not D.bid[k,s]>0: s+=1
    b=D.bid[k,i:s+1]
    return (D.bid[k,s]/ask-1)*100-B.FEES,s,why,(np.nanmax(b)/ask-1)*100
def J(s,default=None): return json.loads(s) if isinstance(s,str) and s not in('null','NaN') else default
