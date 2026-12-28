"""30-s fade (ctl_mr) and 60-s turn (ctl_price_ind) on one-second futures, 14 Nov 2024 to 16 Oct 2026, options at the next minute's open (real minute bars). py twoyear.py a b"""
from lib import *
import sqlite3
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries")); NB=375
H1='D:/ApexOptions/data/research/hist1s/'; fs=sorted((f[-18:-8],f) for f in os.listdir(H1) if f.startswith('fut_')); fs=[x for x in fs if x[0]<'2026-10-17' and x[0] in EXP]
a,b=int(sys.argv[1]),int(sys.argv[2]); rng=np.random.default_rng(a)
def arr(rows):
    x=np.full((NB,4),np.nan)
    for ts,*v in rows:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: x[m]=v
    return x
def ff(x):
    c=pd.Series(x[:,3]).ffill().values; 
    for q in range(4): x[:,q]=np.where(np.isfinite(x[:,q]),x[:,q],c)
    return x
def mr(f):
    disp=np.r_[np.zeros(30),f[30:]-f[:-30]]; o=[]; s=0
    for i in range(600,END):
        x=disp[i]
        if not s:
            if abs(x)>=8: s=1 if x>0 else -1; e=f[i]; done=False
            continue
        e=max(e,f[i]) if s>0 else min(e,f[i])
        if abs(x)<3: s=0; continue
        if not done and (e-f[i])*s>=1: done=True; o.append((i,-s,abs(x)))
    return o
def pt(f):
    w=np.lib.stride_tricks.sliding_window_view(f,61); lo=w.argmin(1); hi=w.argmax(1); o=[]; last=None
    for i in range(600,END):
        j=i-60; b0=f[j]
        for d,k in((1,lo[j]),(-1,hi[j])):
            e=f[j+k]
            if (b0-e)*d>=8 and (f[i]-e)*d>=3 and 60-k<=30 and last!=(d,j+k): last=(d,j+k); o.append((i,d,abs(e-b0)))
    return o
P=[]
for day,fn in fs[a:b]:
    x=pd.read_parquet(H1+fn,columns=['datetime','close']); t=pd.to_datetime(x.datetime); i=((t-pd.Timestamp(day+' 09:15')).dt.total_seconds()).astype(int).values; f=np.full(22501,np.nan); ok=(i>=0)&(i<=22500); f[i[ok]]=x.close.values[ok]; f=pd.Series(f).ffill().bfill().values
    if ok.sum()<8000: continue
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(day+" 09:15",day+" 15:30")))
    O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[day],day+" 09:15",day+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((int(k),r),np.full((NB,4),np.nan))[m]=v
    ff(sp); O={k:ff(v) for k,v in O.items() if np.isfinite(v[:,3]).sum()>200}
    for n,S in(('mr',mr(f)),('price',pt(f))):
        Z=[(i,d,s,0) for i,d,s in S]+[(int(j),d,s,1) for (i,d,s),j in zip(S,rng.integers(600,END-120,len(S)))]
        for i,d,s,r in Z:
            i1=i+2; o=dict(day=day,sig=n,i=i,dir=d,st=s,rnd=r)
            for h in(60,300,900,1800): o[f'f{h}']=(f[min(i1+h,END)]-f[i1])*d
            m=i1//60+1; 
            if m<340 and np.isfinite(sp[m,0]):
                q=O.get((int(round(sp[m,0]/50)*50),'call' if d>0 else 'put'))
                if q is not None and q[m,0]>5:
                    e=q[m,0]; o['prem']=e
                    for h in(5,15,30):
                        l=q[m:m+h,2]<=e*.9; o[f'o{h}']=(-10. if l.any() else 100*(q[min(m+h,NB-1),0]/e-1))-.51
            P.append(o)
pd.DataFrame(P).to_parquet(W+f'data/ty_{a}.parquet'); print(a,b,len(fs),len(P),len(set(p['day'] for p in P)))
