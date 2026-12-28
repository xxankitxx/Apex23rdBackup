"""The one test of RECIPE.md."""
import numpy as np,csv,datetime as dt,collections,time,json
T0=time.time(); B="D:/ApexOptions/research/live23dec/"
exec(open(B+"N/orb_grid.py",encoding="utf-8").read().split("RULES=")[0])
END=300; D={}; TR=[]; skip=collections.Counter()
for d in days:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: skip['index bars missing']+=1; continue
    ff(sp); O={}
    for k,r,ts,o,c in con.execute("select strike,right,ts,o,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((k,r[0]),np.full((NB,2),np.nan,np.float32))[m]=o,c
    P={}
    for key,a in O.items():
        if np.isfinite(a[:,1]).sum()<=200: continue
        last=np.nan; q=a[:,0].copy()
        for m in range(NB):
            if np.isfinite(q[m]) and np.isfinite(a[m,1]): last=a[m,1]
            else: q[m]=last
        P[key]=q
    dte=(dt.date.fromisoformat(EXP[d])-dt.date.fromisoformat(d)).days; D[d]=(sp,P,dte)
    hi,lo=np.nanmax(sp[:30,1]),np.nanmin(sp[:30,2]); R=hi-lo; t=None
    for m in range(30,END-1):
        u,v=sp[m,1]>=hi+.05,sp[m,2]<=lo-.05
        if u or v: t=(m,(1 if sp[m,3]>=(hi+lo)/2 else -1) if u and v else 1 if u else -1,u and v); break
    if t is None: skip['no break']+=1; continue
    m,s,both=t; lv=hi+.05 if s>0 else lo-.05; e=m+1; k=float(round(sp[m,3]/50)*50); o=P.get((k,'c' if s>0 else 'p'))
    if o is None or not o[e]>5: skip['no option price']+=1; continue
    x,why=END,'time'
    for q in range(e,END):
        if (sp[q,2]<=lv-2*R if s>0 else sp[q,1]>=lv+2*R): x,why=q+1,'stop'; break
        if (sp[q,1]>=lv+5*R if s>0 else sp[q,2]<=lv-5*R): x,why=q+1,'target'; break
    TR.append(dict(day=d,dte=dte,side=s,e=e,x=x,why=why,strike=k,R=R,en=float(o[e]),ex=float(o[x]),gross=100*(float(o[x])/float(o[e])-1),idx=s*(sp[x,0]-sp[e,0]),both=bool(both)))
g=np.array([t['gross'] for t in TR]); n=len(g); net=g-.51; rng=np.random.default_rng(15)
csv.DictWriter(f:=open("trades.csv","w",newline=""),TR[0]).writeheader(); csv.DictWriter(f,TR[0]).writerows(TR); f.close()
print("sessions",len(days),"usable",len(D),"trades",n,dict(skip),"both-sides minutes",sum(t['both'] for t in TR))
def line(nm,ix):
    ix=np.flatnonzero(ix); v=net[ix]
    if len(v)==0: return print(nm,"none")
    b=v[rng.integers(0,len(v),(4000,len(v)))].mean(1); w=v[v>0]; l=v[v<=0]; ii=np.array([TR[i]['idx'] for i in ix])
    print("%-16s trades=days %d LOST %d (%.0f%%) | net %+.2f (%+.2f to %+.2f) before costs %+.2f double cost %+.2f | sum %+.0f, best five %+.0f | median %+.1f avg win %+.1f avg loss %+.1f worst %+.0f | index pts %+.1f"%(nm,len(v),(v<0).sum(),100*(v<0).mean(),v.mean(),*np.percentile(b,[2.5,97.5]),v.mean()+.51,v.mean()-.51,v.sum(),np.sort(v)[-5:].sum(),np.median(v),w.mean() if len(w) else 0,l.mean() if len(l) else 0,v.min(),ii.mean()))
G=lambda f:np.array([f(t) for t in TR])
line("ALL",G(lambda t:True))
for y in ('2024','2025','2026'): line(y,G(lambda t:t['day'][:4]==y))
line("call",G(lambda t:t['side']>0)); line("put",G(lambda t:t['side']<0))
for y in ('2025','2026'):
    for s,nm in ((1,'call'),(-1,'put')): line(y+" "+nm,G(lambda t:t['day'][:4]==y and t['side']==s))
line("expiry day",G(lambda t:t['dte']==0)); line("other days",G(lambda t:t['dte']>0))
for w in ('stop','target','time'): line("exit "+w,G(lambda t:t['why']==w))
print("median entry minute after open %d, median hold %d"%(np.median(G(lambda t:t['e'])),np.median(G(lambda t:t['x']-t['e']))))
cum=np.cumsum(net); print("longest losing run",max(len(z) for z in "".join('L' if a<0 else 'W' for a in net).split('W')))
pool=collections.defaultdict(list)
for d in D: pool[D[d][2]].append(d)
K=2000; M=np.full((K,n),np.nan); I=np.full((K,n),np.nan); redraw=0
for j,t in enumerate(TR):
    ds=pool[t['dte']]; h=t['x']-t['e']; c='c' if t['side']>0 else 'p'; a=0
    while a<K:
        d=ds[rng.integers(len(ds))]; e=int(rng.integers(31,END-h+1)); sp,P,_=D[d]; o=P.get((float(round(sp[e-1,3]/50)*50),c))
        if o is None or not o[e]>5 or not np.isfinite(o[e+h]): redraw+=1; continue
        M[a,j]=100*(o[e+h]/o[e]-1)-.51; I[a,j]=t['side']*(sp[e+h,0]-sp[e,0]); a+=1
def rnd(nm,ix):
    m=M[:,ix].mean(1); l=(M[:,ix]<0).sum(1); r=net[ix].mean(); q=I[:,ix].mean(1); ri=np.mean([t['idx'] for t,z in zip(TR,ix) if z])
    print("RANDOM %-6s of %d: lost middle %d (real %d) | net mean %+.2f (%+.2f to %+.2f), real %+.2f beats %.1f%% of sets | index pts random %+.1f real %+.1f beats %.1f%%"%(nm,ix.sum(),np.median(l),(net[ix]<0).sum(),m.mean(),*np.percentile(m,[2.5,97.5]),r,100*(m<r).mean(),q.mean(),ri,100*(q<ri).mean()))
rnd("ALL",G(lambda t:True)); rnd("call",G(lambda t:t['side']>0)); rnd("put",G(lambda t:t['side']<0))
for y in ('2025','2026'): rnd(y,G(lambda t:t['day'][:4]==y))
print("redraws",redraw)
# overlap
rows=list(csv.DictReader(open(B+"M/trades_hist.csv"))); print("modes",collections.Counter(r['mode'] for r in rows))
mid=[z for z in {r['mode'] for r in rows} if z not in('pess','opt')]; md=mid[0]; mn=lambda s:(int(s[:2])*60+int(s[3:5])+int(s[6:])/60)-555
by=collections.defaultdict(list)
for r in rows:
    if r['mode']==md: by[r['day']].append((r['book'],mn(r['time_in']),mn(r['time_out']),1 if r['side']=='CE' else -1,float(r['net_ret'])))
C=collections.Counter(); hold=0; tot=0
for t in TR:
    p=by[t['day']]; C['pair traded that day']+=bool(p); C['pair holding at our entry']+=any(a<=t['e']<b for _,a,b,_,_ in p)
    C['pair trade inside our hold']+=any(a<t['x'] and b>t['e'] for _,a,b,_,_ in p); C['same-side pair trade inside our hold']+=any(a<t['x'] and b>t['e'] and s==t['side'] for _,a,b,s,_ in p)
    for bk in ('apex_edge','spot_orb45'): C[bk+' same side entry within 15 min']+=any(b0==bk and s==t['side'] and abs(a-t['e'])<=15 for b0,a,b,s,_ in p)
    C['pair entries that fall inside our hold']+=sum(t['e']<=a<t['x'] for _,a,_,_,_ in p); hold+=t['x']-t['e']
print("OVERLAP mode",md,"pair trades",sum(map(len,by.values())),"our minutes held",hold); [print("  ",k,v,"%.0f%% of our trades"%(100*v/n)) for k,v in C.items()]
pd={d:sum(z[4] for z in v) for d,v in by.items()}; a=np.array([(net[i],pd.get(t['day'],0)) for i,t in enumerate(TR)])
print("day correlation with pair %.2f; pair losing days in common %d, ours lost on %d of them"%(np.corrcoef(a.T)[0,1],(a[:,1]<0).sum(),((a[:,1]<0)&(a[:,0]<0)).sum())); print("secs %.0f"%(time.time()-T0))
