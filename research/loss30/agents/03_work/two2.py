"""Two years of minute bars, my ideas. Functions copied from last night's two.py (source up to def run)."""
import sys,sqlite3,pickle,math,numpy as np,time
src=open('D:/ApexOptions/research/shadow30/agents/03_work/two.py',encoding='utf8').read(); src=src.replace("MODE=sys.argv[1]; ",""); exec(src.split("def run(")[0])
def norm(z): return math.exp(-z*z/2)/2.5066
def leave(sp,o,m,d,flat,H,L,early=0,rev=0):
    e=o[m+1,0]; s0=b=sp[m,3]*d; pk=e; q=m+1
    for q in range(m+1,flat):
        c=sp[q,3]*d; b=max(b,c); pk=max(pk,o[q,3])
        if rev:
            if (c<L[rev][q] if d>0 else -c>H[rev][q]): break
            continue
        if b-c>=12 or (pk>=1.18*e and o[q,3]<=.9*pk): break
        if early and s0-c>=early and b-s0<5: break
    return q+1,100*(o[q+1,0]/e-1)-COST,b*d
def run(sp,O,Ks,lo,zero,dte,H,L,ext=0,rest=0,dear=None,up=None,**kw):
    end=330 if zero else 360; flat=345 if zero else 368; out=[];m=11;rt=sw=None;C=sp[:,3];free=0;name={id(v):k for k,v in O.items()}
    while m<end:
        x=C[m]; d=0
        if rt:
            D,l,t,ex=rt; far=(sp[m,1]-l) if D>0 else (l-sp[m,2]); near=(sp[m,2]-l) if D>0 else (l-sp[m,1]); rel=(x-l)*D
            if rel<-3 or m-t>5: rt=None
            elif ex and near<=2: d=D; rt=None
            else: rt[3]=ex or far>=5; m+=1; continue
        if not d:
            b=1 if x>H[12][m] else -1 if x<L[12][m] else 0
            if b and sw and sw[0]==b and (x-sw[1])*b<=0: b=0
            if b and ext: rt=[b,H[12][m] if b>0 else L[12][m],m,(x-(H[12][m] if b>0 else L[12][m]))*b>=5]
            if not b or ext: m+=1; continue
            d=b
        o=pick(O,Ks,lo,m,d)
        if m<free or o is None or not o[m+1,0]>5: m+=1; continue
        if dear is not None or up is not None:
            K,r=name[id(o)]; u=O.get((K,'PE' if r=='CE' else 'CE'))
            if u is not None and m>0:
                if up is not None:
                    if 100*((o[m,3]+u[m,3])/(o[m-1,3]+u[m-1,3])-1)<=up: m+=1; continue
                else:
                    a,b2=o[m-1,3],u[m-1,3]; F=K+(a-b2)*d; sd=max(1,(max(a,b2)-abs(a-b2)/2)*2.5066); z=(F-K)*d/sd; dF=(C[m]-C[m-1])*d; T=max(5.,dte*1440+375-m); v=a+N_(z)*dF+.5*norm(z)/sd*dF*dF-(a-max(0,(F-K)*d))/(2*T)
                    if v>0 and 100*(o[m+1,0]/v-1)>dear: m+=1; continue
        q,c,bst=leave(sp,o,m,d,flat,H,L,**kw); out.append((m,d,q,c,bst)); sw=None if kw.get('rev') else (d,bst); rt=None; free=q+rest; m=q
    return out
from rules import S
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries"))
days=sorted(d for (d,) in con.execute("select distinct substr(ts,1,10) from bars where kind='opt' and interval='1minute'") if d<'2026-10-17'); P,N=int(sys.argv[1]),int(sys.argv[2]); out={};ctl=[];t0=time.time()
def arr(rows):
    a=np.full((NB,4),np.nan)
    for ts,*v in rows:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: a[m]=v
    return a
for day in days[P::N]:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(day+" 09:15",day+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[day],day+" 09:15",day+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((float(k),'CE' if r=='call' else 'PE'),np.full((NB,4),np.nan))[m]=v
    ff(sp); O={k:ff(a) for k,a in O.items() if np.isfinite(a[:,3]).sum()>200}; Ks=sorted({k for k,_ in O}); dte=int((np.datetime64(EXP[day])-np.datetime64(day)).astype(int)); zero=dte==0; lo=.65 if zero else .52 if dte>=3 else .60; H={};L={}
    for w in(6,12,24):
        h=np.full(NB,np.nan);l=h.copy()
        for m in range(5,NB): h[m]=sp[max(0,m-w):m,1].max(); l[m]=sp[max(0,m-w):m,2].min()
        H[w]=h;L[w]=l
    for ext in(5,0):
        for n,t,k in S:
            if n[0]=='4' and ext: continue
            k=dict(k); 
            if 'rev' in k: k['rev']//=60
            out[(n,t,ext,day)]=run(sp,O,Ks,lo,zero,dte,H,L,ext,**k)
    r=np.random.default_rng(int(day.replace('-','')))
    for m in r.integers(11,320,20):
        d=int(r.choice([-1,1])); o=pick(O,Ks,lo,int(m),d)
        if o is None or not o[m+1,0]>5: continue
        for n,t,k in S:
            if n[0] in'034':
                k=dict(k)
                if 'rev' in k: k['rev']//=60
                ctl.append((day,n,t,leave(sp,o,int(m),d,345 if zero else 368,H,L,**k)[1]))
pickle.dump((S,out,ctl),open(f'two_{P}.pkl','wb')); print(len({k[3] for k in out}),'days',round(time.time()-t0))
