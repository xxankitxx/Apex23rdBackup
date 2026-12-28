import sys,sqlite3,numpy as np,pickle
src=open("D:/ApexOptions/research/live23dec/N/orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src)
rng=np.random.default_rng(4); VV=[('now',0,0)]+[(m,x,T) for m in('R1','R2') for x in(3,5,8) for T in(1,2,5)]
def ex(o,sp,q,e,s,first):   # held from minute q (bought at e); first=True if bought at that minute's open
    pk=e; fl=-1; bs=sp[q-1,3]
    for n in range(15):
        m=q+n
        if m>=345: return o[345,0]/e-1,m
        O,H,L,C=o[m]; st=max(.85,1+fl) if fl>-1 else .85
        if n==0 and not first: O=e
        if L<=e*st: return min(st,O/e)-1,m
        if H>=e*1.6 and (n or first): return .6,m
        pk=max(pk,C if (n==0 and not first) else H); g=pk/e-1
        if g>=.15: fl=max(fl,.02,.2*g)
        c=sp[m,3]; bs=max(bs,c) if s>0 else min(bs,c)
        if (bs-c)*s>=25: return o[min(m+1,374),0]/e-1,m+1
    return o[min(q+15,374),0]/e-1,q+15
def var(o,sp,q,s,v):
    e=o[q,0]; m,x,T=v
    if m=='now': r=ex(o,sp,q,e,s,True); return 100*r[0]-COST,r[1]
    lim=e*(1-x/100)
    for j in range(q,q+T):
        if o[j,2]<=lim:
            op=j>q and o[j,0]<=lim; p=o[j,0] if op else lim; return 100*ex(o,sp,j,p,s,op)[0]-COST,j
    if m=='R2': return 100*ex(o,sp,q+T,o[q+T,0],s,True)[0]-COST,q+T
    return np.nan,q
X=[d for d in days if EXP[d]==d]; OUT={20:[],10:[]}; RN=[]
for d in X:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(d,d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((int(k),r),np.full((NB,4),np.nan))[m]=v
    for a in O.values():
        ff(a)
    def opt(m,s):
        o=O.get((int(round(sp[m,3]/50)*50-s*50),'call' if s>0 else 'put')); return o if o is not None and np.isfinite(o[m-2:m+8]).all() and o[m+1,0]>5 else None
    sig=[]
    for th in(20,10):
        m=11
        while m<325:
            c=sp[m,3]; v=c-sp[m-3,3]; s=1 if c>sp[m-10:m,1].max() and v>=th else -1 if c<sp[m-10:m,2].min() and -v>=th else 0
            o=opt(m,s) if s else None
            if o is None: m+=1; continue
            q=m+1; R=[var(o,sp,q,s,v) for v in VV]; run=100*(o[q,0]/o[q-2,0]-1); OUT[th].append((d,m,s,run,[r[0] for r in R],o[q,0])); m=max(m+1,R[0][1]+1)
            if th==20: sig.append(q)
    cand=[]
    for m in range(11,325):
        if any(abs(m+1-q)<3 for q in sig): continue
        for s in(1,-1):
            o=opt(m,s)
            if o is not None: cand.append((m,s,100*(o[m+1,0]/o[m-1,0]-1)))
    ca=np.array(cand) if cand else np.zeros((0,3))
    for t in [t for t in OUT[20] if t[0]==d]:
        c=ca[abs(ca[:,2]-t[3])<=max(3,.15*abs(t[3]))] if len(ca) else ca
        if len(c)<3: continue
        for m,s,run in c[rng.integers(0,len(c),8)]: RN.append((d,t[3],[var(opt(int(m),s),sp,int(m)+1,s,v)[0] for v in VV]))
pickle.dump((VV,OUT,RN),open('two.pkl','wb'))
