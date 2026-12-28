from lib import *; import pickle,sys
def book(P,S,e,d,H,L,lv,rule='base',x=None,stop=10,arm=18,tr=10,gap=15):
    """P last price, S Nifty, both from the buy second (index 0) to 15:00. returns second the sign appears, reason"""
    n=len(P)-1; s0=S[0]; far=L if d>0 else H; edge=H if d>0 else L; g=(S-s0)*d; run=np.fmax.accumulate(np.r_[e,P[1:]]); ev=[]
    def add(c,w,a=1):
        c=c.copy(); c[:a]=False; t=first(c)
        if t is not None: ev.append((t,w))
    if rule=='N5': gap=x
    ls=[(v-s0)*d for v in lv]; tg=next((v for v in ls if v>=gap),None)
    add((S-far)*d<=0,'RANGE'); add(P<=e*(1-stop/100),'STOP'); add((run>=e*(1+arm/100))&(P<=run*(1-tr/100)),'LOCK')
    if tg is not None:
        hit=g>=tg
        if rule!='N1': add(hit,'BOOK')
        else:
            c=hit.copy(); c[0]=False; t=first(c)
            if t is not None:
                nt=next((v for v in ls if v>=tg+15),None); add(g<=tg-x,'FLOOR',t+1)
                if nt is not None: add(g>=nt,'BOOK2',t)
    b=np.fmax.accumulate(g)
    if rule=='N2' and tg is not None:
        add((b>=x*tg)&((S-edge)*d<=0),'N2')
    if rule=='N3':
        w=x*(H-L); add((b>=w)&(b-g>=w),'N3')
    if rule=='N4':
        new=np.r_[True,run[1:]>run[:-1]]; last=np.maximum.accumulate(np.where(new,np.arange(n+1),0)); add((run>=e*1.05)&(np.arange(n+1)-last>=x*60)&(P>e),'N4')
    if not ev: return n,'TIME'
    return min(ev,key=lambda q:q[0])
SET=[('base',None)]+[('N1',x) for x in(5,10,15)]+[('N2',x) for x in(1/3,.5,2/3)]+[('N3',x) for x in(.15,.25,.35)]+[('N4',x) for x in(10,20,30)]+[('N5',x) for x in(25,40,60)]
nm=lambda s:s[0]+('' if s[1] is None else ' %.2f'%s[1])
def run(sets):
    A=[]
    for r in two():
        P=r['P'][300:];S=r['S'][r['i']:]; m=min(len(P),len(S));P,S=P[:m],S[:m];o={}
        for k,kw in sets.items():
            t,w=book(P,S,r['e'],r['d'],r['H'],r['L'],r['lv'],**kw); o[k]=(100*(float(P[min(t+1,m-1)])/r['e']-1)-.51,t,w)
        A.append(dict(set=r['kind'],day=r['day'],o=o,stored=r['net'],d=r['d']))
    for r in pickle.load(open(H+'live.pkl','rb')):
        o={}
        ask=r['ask'] if r['ask']>0 else r['e']
        for k,kw in sets.items():
            P=np.where(np.isfinite(r['ltp'])&(r['ltp']>0),r['ltp'],np.nan); t,w=book(P,r['sp'],r['e'],r['d'],r['H'],r['L'],r['lv'],**kw); j=min(t+1,len(P)-1); o[k]=(100*(float(r['bid'][j])/ask-1)-.30,t,w)
        A.append(dict(set='live',day=r['day'],tm=r['tm'],c=f"{int(r['K'])} {r['rr']}",o=o,pk=[100*(np.nanmax(r['bid'][:o[k][1]+1])/r['e']-1) for k in o],rec=r['ret']))
    return A
