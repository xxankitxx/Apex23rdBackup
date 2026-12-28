# two earlier years, idea 2 (and 6): random purchases every 5 minutes and 12-minute breaks, +20/-10/30; rule read at minute closes, sold at the next open
import sqlite3,numpy as np,sys,warnings; warnings.simplefilter("ignore")
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries")); NB=375
AD=sorted(d for (d,) in con.execute("select distinct substr(ts,1,10) from bars where kind='opt' and interval='1minute'") if d<'2026-10-17'); P,M=map(int,sys.argv[1].split('/')); days=AD[P::M]
def ff(a):
    for m in range(1,NB):
        if not np.isfinite(a[m,3]): a[m]=a[m-1,3]
    return a
mi=lambda ts:int(ts[11:13])*60+int(ts[14:16])-555; O=[]
for d in days:
    sp=np.full((NB,4),np.nan)
    for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")):
        if 0<=mi(ts)<NB: sp[mi(ts)]=v
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); Q={}; kk=np.round(sp[np.isfinite(sp[:,3]),3]/50)*50
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and strike between ? and ? and ts between ? and ?",(EXP[d],kk.min()-60,kk.max()+60,d+" 09:15",d+" 15:30")):
        if 0<=mi(ts)<NB: Q.setdefault((k,r),np.full((NB,4),np.nan))[mi(ts)]=v
    Q={k:ff(a) for k,a in Q.items() if np.isfinite(a[:,3]).sum()>200}
    for m in range(13,340):
        if not np.isfinite(sp[m-13,3]): continue
        hi,lo=sp[m-13:m-1,1].max(),sp[m-13:m-1,2].min(); br='call' if sp[m-1,3]>hi>=sp[m-2,3] else 'put' if sp[m-1,3]<lo<=sp[m-2,3] else None
        k=float(round(sp[m-1,3]/50)*50)
        for r in('call','put'):
            kinds=([0] if m%5==0 else [])+([1] if br==r else [])
            if not kinds: continue
            o=Q.get((k,r)); p=Q.get((k,'put' if r=='call' else 'call'))
            if o is None or p is None or not o[m,0]>5: continue
            e=o[m,0]; end=min(m+30,NB-2); res=None; peak=-99; up=-1; fire={}; alive=[]
            for q in range(m,end):
                if o[q,2]<=e*.9: res=-10.; break
                peak=max(peak,100*(o[q,1]/e-1)); 
                if o[q,1]>=e*1.2: res=20.; break
                c=100*(o[q,3]/e-1)
                if peak>=5 and up<0: up=q
                if up>=0:
                    nx=100*(o[q+1,0]/e-1); alive.append((q-up,nx)); g=100*(p[q,3]/p[q-1,3]-1)
                    for x in(1,2,4):
                        if x not in fire and g>=x and 100+c>=(100+peak)*.98: fire[x]=(q-up,nx)
            if res is None: res=100*(o[end-1,3]/e-1)
            for kd in kinds:
                O.append((AD.index(d),kd,EXP[d]==d,res,peak,*[z for x in(1,2,4) for z in(fire.get(x,(-1,np.nan)))],np.mean([a[1] for a in alive]) if alive else np.nan))
A=np.array(O,float); np.save(f'D:/ApexOptions/research/loss30/agents/19_work/tw{P}.npy',A); print(len(days),len(A))
