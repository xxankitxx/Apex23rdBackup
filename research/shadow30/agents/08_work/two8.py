from lib8 import *
import time,os
from sim import _c
from collections import defaultdict
src=open("D:/ApexOptions/research/live23dec/N/orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; os.chdir('D:/ApexOptions/research/live23dec/N'); exec(src); os.chdir('D:/ApexOptions/research/shadow30/agents/08_work')
src2=open("D:/ApexOptions/research/books25dec/agents/10_work/two.py").read(); swap=False; a=src2.index('def path'); b_=src2.index('OUT=[]'); exec(src2[a:b_])
B.FEES=.51; t0=time.time(); rng=np.random.default_rng(4)
RL=[None,('Q',60),('Q',90),('Q',120),('O',99999),('O',180),('H',5),('H',15),('H',30),('T',5),('T',7),('T',10),('S','ts'),('S','st15'),('S','pgb'),('S','pm')]
L=defaultdict(list); LR=defaultdict(list); TH=defaultdict(list); ds=list(days)
for ii,d in enumerate(ds):
    exp=EXP[d]==d; pre=not exp and ii+1<len(ds) and ds[ii+1]==EXP[d]
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); sp=ff2(sp); dte=(np.datetime64(EXP[d])-np.datetime64(d)).astype(int); D=F(); D.day=d; D.spot=np.full(24600,np.nan); D.spot[900:900+NB*60]=path(sp); _c.clear(); C={}
    def opt(k,r):
        if (k,r) not in C:
            a=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(EXP[d],float(k),r,d+" 09:15",d+" 15:30")))
            if np.isfinite(a[:,3]).sum()<200: C[(k,r)]=None
            else:
                a=ff2(ff(a)); z=np.full(24600,np.nan); z[900:900+NB*60]=path(a); C[(k,r)]=(a,z)
        return C[(k,r)]
    def buy(m,s,k=None,rule=None,sib='y'):      # buy at the open of minute m
        if m>=NB-2: return None
        k=k or int(round(sp[m-1,3]/50)*50-(s*50 if exp else 0)); o=opt(k,'call' if s>0 else 'put')
        if o is None or not np.isfinite(o[0][m,0]) or o[0][m,0]<5: return None
        D.bid=o[1][None,:]; x=ex(prep(D,0,900+m*60,float(o[0][m,0]),s>0,exp,k,13,dte),rule,sib)
        return None if x is None else x+(k,)
    sc=sp[:,3]; sig=[]; arm=None
    for m in range(11 if exp else 21,325 if exp else 344):       # signals (as report 10), every minute
        s=0
        if exp:
            v=sc[m]-sc[m-3]; s=1 if sc[m]>sp[m-10:m,1].max() and v>=20 else -1 if sc[m]<sp[m-10:m,2].min() and -v>=20 else 0
        else:
            v=sc[m]-sc[m-20]; f=1 if sc[m]>sc[m-20:m].max() and v>=40 else -1 if sc[m]<sc[m-20:m].min() and -v>=40 else 0
            if f:
                if arm is None or arm[0]!=f: arm=[f,sc[m-20],sc[m],sc[m],m]
                else: arm[2]=arm[3]=sc[m]
            elif arm:
                if m-arm[4]>15: arm=None
                else:
                    a=arm; g=a[0]
                    if g*(sc[m]-a[2])>0: a[2]=a[3]=sc[m]
                    a[3]=min(a[3],sc[m]) if g>0 else max(a[3],sc[m]); imp=abs(a[2]-a[1]); ret=abs(a[2]-a[3])
                    if imp>0 and ret>.75*imp: arm=None
                    elif imp>0 and ret>=.5*imp and g*(sc[m]-a[3])>=5: s=g; arm=None
        if s: sig.append((m+1,s))
    rs=sorted((int(rng.integers(21,325)),int(rng.choice([-1,1]))) for _ in range(12))
    def chain(sg,R,out):
        free=0; sib='y'; rule=None
        if R and R[0]=='S' and R[1]!='pm': sib=R[1]
        if R and R[0] in 'QT': rule=R
        for m,s in sg:
            if m<free or (R==('S','pm') and exp and m>=255): continue
            x=buy(m,s,None,rule,sib)
            if x is None: continue
            out[R].append((d,exp,m,x[0],0)); free=m+x[1]//60+2; e2=m+(x[1]+59)//60
            if R and R[0]=='O' and exp and x[2]=='SL' and x[1]<=R[1] and e2<325:
                y=buy(e2,-s)
                if y: out[R].append((d,exp,e2,y[0],1)); free=e2+y[1]//60+2
            if R and R[0]=='H' and x[2]=='FLOOR':
                a=opt(x[4],'call' if s>0 else 'put')[0]; pk=np.nanmax(a[m:e2,1]) if e2>m else a[m,1]
                h=[q for q in range(e2,min(e2+R[1],325 if exp else 344)) if a[q,3]>pk]
                if h:
                    y=buy(h[0]+1,s,x[4])
                    if y: out[R].append((d,exp,h[0]+1,y[0],1)); free=h[0]+1+y[1]//60+2
    for R in RL: chain(sig,R,L); chain(rs,R,LR)
    if pre:
        for tag,sd,gap in(('own10',1,10),('own30',1,30),('own60',1,60),('other10',-1,10),('random',0,0)):
            free=0; last={1:-99,-1:-99}
            ms=[(m,1 if sc[m]>sc[m-1] else -1) for m in range(2,340) if abs(sc[m]-sc[m-1])>=8] if tag!='random' else sorted((int(rng.integers(3,340)),int(rng.choice([-1,1]))) for _ in range(20))
            for m,s in ms:
                if m-last[s]<gap: continue
                last[s]=m
                if m+1<free: continue
                x=buy(m+1,s*(sd or 1))
                if x: TH[tag].append((d,exp,m+1,x[0],0)); free=m+2+x[1]//60
pickle.dump((dict(L),dict(LR),dict(TH)),open('two8.pkl','wb')); print('done',time.time()-t0)
