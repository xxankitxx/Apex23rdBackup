"""Night of 23 Dec. Opening-range breakouts held for the day's move, on real option minute bars (14 Nov 2024 to 16 Oct 2026).
FIXED BEFORE ANY RESULT: 24 rules = range of 15/30/45 min x strike at the money or 100 points in the money x exit
(premium stop 10, 20, 35 %, or spot closing back through the middle of the range), every one sold at 15:00.
Entry: next minute's open after a spot minute closes outside the range, 09:15+R to 13:30, first break of each side, one position.
Inside a minute the stop is assumed first. Cost 0.51 % a trade. CHOICE: best mean day result on the first half of the days;
JUDGED: that one rule on the second half only. Days are resampled for the ranges."""
import sqlite3,collections,itertools,json,numpy as np
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
EXP=dict(con.execute("select day,expiry from expiries")); NB=375; COST=.51
def arr(rows):
    a=np.full((NB,4),np.nan)
    for ts,*v in rows:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: a[m]=v
    return a
def ff(a):
    for m in range(1,NB):
        if not np.isfinite(a[m,3]): a[m]=a[m-1,3]
    return a
days=[d for (d,) in con.execute("select distinct substr(ts,1,10) from bars where kind='opt' and interval='1minute'") if d<'2026-10-17']; days.sort()
RULES=list(itertools.product((15,30,45),(0,100),(10,20,35,'mid')))
def run(day):
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(day+" 09:15",day+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: return None
    ff(sp); e=EXP[day]; cache={}
    def opt(k,r):
        if (k,r) not in cache:
            a=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(e,float(k),r,day+" 09:15",day+" 15:30")))
            cache[(k,r)]=ff(a) if np.isfinite(a[:,3]).sum()>200 else None
        return cache[(k,r)]
    out={}
    for R,itm,ex in RULES:
        hi,lo=np.nanmax(sp[:R,1]),np.nanmin(sp[:R,2]); mid=(hi+lo)/2; m=R; used=set(); tr=[]
        while m<255:
            c=sp[m,3]; s=1 if c>hi else -1 if c<lo else 0
            if s==0 or s in used: m+=1; continue
            used.add(s); k=round(c/50)*50-s*itm; o=opt(k,'call' if s>0 else 'put')
            if o is None or not np.isfinite(o[m+1,0]) or o[m+1,0]<=5: tr.append((None,s)); m+=1; continue
            en=o[m+1,0]; q=m+1; x=None
            while q<345:
                if ex=='mid':
                    if (sp[q,3]-mid)*s<0: x=o[min(q+1,NB-1),0]; q+=1; break
                else:
                    st=en*(1-ex/100)
                    if o[q,2]<=st: x=min(st,o[q,0]) if q>m+1 else st; break
                q+=1
            if x is None: x=o[345,0]
            tr.append((100*(x/en-1)-COST,s)); m=q+1
        out[(R,itm,ex)]=tr
    return out
RES={d:r for d in days if (r:=run(d))}
D=sorted(RES); half=len(D)//2; A,B=D[:half],D[half:]; rng=np.random.default_rng(3)
print("days",len(D),"first half",A[0],A[-1],"second",B[0],B[-1],"no strike",sum(x is None for r in RES.values() for t in r.values() for x,_ in t))
def st(rule,ds):
    v=[[x for x,_ in RES[d][rule] if x is not None] for d in ds]; dr=np.array([100*(np.prod([1+x/100 for x in t])-1) for t in v]); n=sum(map(len,v)); s=np.array([sum(t) for t in v]); c=np.array([len(t) for t in v])
    i=rng.integers(0,len(v),(4000,len(v))); q=s[i].sum(1)/c[i].sum(1)
    return dict(n=n,lost=sum(x<0 for t in v for x in t),mean=s.sum()/n,lo=np.percentile(q,2.5),hi=np.percentile(q,97.5),day=dr.mean(),lose=int((dr<0).sum()),nd=int((c>0).sum()),top5=np.sort(dr)[-5:].sum(),tot=dr.sum())
f=lambda z:"trades %d lost %d | per trade %+.2f (%+.2f to %+.2f) | losing days %d of %d | day sum %+.0f, best five %+.0f"%(z['n'],z['lost'],z['mean'],z['lo'],z['hi'],z['lose'],z['nd'],z['tot'],z['top5'])
a={r:st(r,A) for r in RULES}
for r in sorted(RULES,key=lambda r:-a[r]['day']): print("first half",r,f(a[r]))
best=max(RULES,key=lambda r:a[r]['day']); print("\nCHOSEN",best); print("second half",f(st(best,B)))
print("\nfor the record, all 24 on the second half (not a choice):")
for r in RULES: print(r,f(st(r,B)))
