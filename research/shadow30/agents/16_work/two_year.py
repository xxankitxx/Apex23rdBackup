import sqlite3,numpy as np,pandas as pd,pickle
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
EXP=dict(con.execute("select day,expiry from expiries")); NB=375; COST=.51; OUT=355
def ff(a):
    d=pd.DataFrame(a); d[3]=d[3].ffill()
    for c in range(3): d[c]=d[c].fillna(d[3])
    return d.values
def load(d):
    q="select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?"
    a=np.full((NB,4),np.nan)
    for ts,*v in con.execute(q,(d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: a[m]=v
    if np.isfinite(a[:,3]).sum()<300: return None
    O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((k,r),np.full((NB,4),np.nan))[m]=v
    return ff(a),{k:ff(a) for k,a in O.items() if np.isfinite(a[:,3]).sum()>200}
def exits(o,m):
    e=o[m,0]; H,L,C=o[m:OUT,1],o[m:OUT,2],o[m:OUT,3]; n=len(C); r={}
    if n<5 or not e>5: return None
    for t in(10,30,60): r[f'E1_{t}']=C[min(t-1,n-1)]
    def stop(lv,tg=None):   # stop first inside a minute
        s=L<=lv; h=(H>=tg) if tg else np.zeros(n,bool); a=s|h
        if not a.any(): return C[-1]
        i=int(a.argmax()); return min(lv[i] if np.ndim(lv) else lv,o[m+i,0] if i else 1e9) if s[i] else tg
    st=np.full(n,e*.9); r['E2_20']=stop(st,e*1.2); r['E2_40']=stop(st,e*1.4); r['E2_none']=stop(st)
    pk=np.maximum(e,np.concatenate([[e],np.maximum.accumulate(H)[:-1]]))
    for g in(8,15,25): r[f'E3_{g}']=stop(pk*(1-g/100))
    r['M']=stop(np.where(pk*.85>e*.9,pk*.85,e*.9))
    return {k:100*(v/e-1)-COST for k,v in r.items()}
if __name__=='__main__':
    rng=np.random.default_rng(3); rows=[]; mv=[]
    days=sorted(d for (d,) in con.execute("select distinct substr(ts,1,10) from bars where kind='opt' and interval='1minute'") if d<'2026-10-17'); hist=[]
    for d in days:
        z=load(d)
        if z is None: continue
        s,O=z; c=s[:,3]; op=s[0,0]; r30=np.ptp(s[:30,1:3]); big=len(hist)>=10 and r30>np.median(hist[-10:]); hist.append(r30); expd=EXP[d]==d; E=[]
        run_h=np.maximum.accumulate(s[:,1]); run_l=np.minimum.accumulate(s[:,2])
        for X in(.20,.25,.30):
            last={1:-99,-1:-99}
            for m in range(1,330):
                b=s[max(0,m-5),0] if m<5 else c[m-5]; g=(c[m]/b-1)*100
                for sg in(1,-1):
                    if sg*g>=X and (c[m]>=run_h[m]-c[m]*1e-4 if sg>0 else c[m]<=run_l[m]+c[m]*1e-4) and m-last[sg]>=60: last[sg]=m; E.append((f'M1_{X:.2f}',m,sg))
        free=0
        for m in range(12,330):
            if m<free: continue
            hi,lo=s[m-12:m,1].max(),s[m-12:m,2].min(); sg=1 if c[m]>hi else -1 if c[m]<lo else 0
            if sg: E.append(('dc12',m,sg)); free=m+15
        hi,lo=s[:30,1].max(),s[:30,2].min(); u=set()
        for m in range(30,330):
            sg=1 if c[m]>hi else -1 if c[m]<lo else 0
            if sg and sg not in u: u.add(sg); E.append(('orb30',m,sg))
        for m in rng.integers(1,330,12): E.append(('random',int(m),int(rng.choice([1,-1]))))
        for n,m,sg in E:
            k=np.floor(c[m]/50)*50 if sg>0 else np.ceil(c[m]/50)*50; o=O.get((float(k),'call' if sg>0 else 'put'))
            if o is None: continue
            r=exits(o,m+1)
            if r is None: continue
            j=min(m+61,NB); up=sg*(s[m+1:j,1 if sg>0 else 2]-c[m]); dn=-sg*(s[m+1:j,2 if sg>0 else 1]-c[m]); a=np.argmax(up>=80) if (up>=80).any() else 999; b=np.argmax(dn>=40) if (dn>=40).any() else 999
            rows.append(dict(day=d,ent=n,m=m,sg=sg,big=big,with1030=bool(m>=75 and sg*(c[75]-op)>0),exp=expd,good=a<b,**r))
    pd.DataFrame(rows).to_pickle('Y2.pkl'); print(len(rows),len(hist))
