# Reads the one-second check. secstats.py <folder> <name>
from stats16 import *
S,name=sys.argv[1:3]; t=T(S,name,"25-71"); a=t.a; ex="ex_"; print("==",name,t.span,"visits to levels",int(t.nm.sum()),"ordinary",int(t.od.sum()),"all prices 12.5 off the fifties",int(t.grid.sum()),"undecided",round(100*(a["out"]==2)[t.nm].mean(),1),"%")
f=np.isfinite(a["y"]); say=lambda m:f"held {100*a['y'][m&f].mean():5.1f} coin {100*a['coin'][m&f].mean():5.1f} n {int((m&f).sum())}"
S9=(np.digitize(a["pace"],[.38,.55])*3+np.digitize(a["app10"]/a["U"],[1,2])).astype(int)      # nine groups only (pace, distance come): 46 days are too few for 36
def cmp(nm,m1,m2,v=ex,k=100): r=t.diff(m1,m2,v,S9); print(f"  {nm:52s} {say(m1)} | {rg(r,k)}")
print("A. the same visits and rules, to the second (against every price 12.5 off the fifties)")
for nm,m in kinds(t): cmp(nm,m,t.grid)
cmp("all levels against ordinary prices, far from all",t.nm,t.od)
for v,nm in (("m10","next 10 minutes, points"),("m30","next 30 minutes, points")): r=t.diff(t.nm,t.grid,v,S9); print("  all levels,",nm,rg(r))
N,H,F=t.nm,a["Hd"],a["Fd"]; nev=N&(H==0)&(F==0)&~np.isfinite(a["ageT"])
for nm,p,q in (("held once",1,1),("held twice",2,2),("held 3 times or more",3,99)): cmp(nm+" against never tested",N&(H>=p)&(H<=q)&(F==0),nev)
cmp("held and broken before against held, never broken",N&(H>=1)&(F>=1),N&(H>=1)&(F==0)); cmp("broken, then from the other side, against ordinary",N&(a["flip"]==1),t.grid&(a["flip"]==1))
for nm,x,m in (("fresh hold against forgotten",np.exp(-a["ageH"]/TAU),N&(H>=1)),("strength 0 to 100",a["S"]/100,N&np.isfinite(a["S"])),("depth 0 to 100 %",1-.5**(a["H"]+a["F"]+.5*a["T"]),N&np.isfinite(a["S"]))): r=t.slope(m,x,ex); print(f"  {nm:52s} n {r['n1']} | {rg(r,100)}")
# B. the page's own test
Z=[np.load(q) for q in sorted(glob.glob(f"{S}/{name}_*.npz"),key=lambda q:int(q.rsplit("_",1)[1][:-4]))]; C=list(Z[0]["qcol"]); Q=np.concatenate([z["Q"] for z in Z]).astype(float); g=lambda c:Q[:,C.index(c)]
o=np.lexsort((g("k"),g("side"),g("day"))); keep=np.ones(len(Q),bool); lastk={}                  # levels within two widths touched within 30 seconds from the same side count once
d,s,k,X,w,nm=[g(c)[o] for c in ("day","side","k","X","w","named")]
for i in range(len(o)):
    j=i-1
    while nm[i] and j>=0 and d[j]==d[i] and s[j]==s[i] and k[i]-k[j]<=30:
        if nm[j] and keep[o[j]] and abs(X[j]-X[i])<=2*w[i]: keep[o[i]]=False; break
        j-=1
Q=Q[keep]; out=g("out"); ok=out!=2; Q=Q[ok]; out=g("out"); day=(g("day")-25).astype(int); nd=46; W=np.random.default_rng(195).multinomial(nd,np.ones(nd)/nd,size=DR)
y=(out==1).astype(float); st=out==3; coin=np.clip((g("x")+2)/4.5,0,1); e=np.where(st,np.nan,y-coin); L=g("named")==1; G=g("named")==0; OR=G&(g("ex")==0); h,b,z=g("held45"),g("broke45"),g("stall45"); SS=g("S")
def est(m,v): m=m&np.isfinite(v); u=np.bincount(day[m],v[m],nd); n=np.bincount(day[m],minlength=nd); return u.sum()/n.sum(),(W@u)/np.maximum(W@n,1)
def vs(nm,m1,m2):
    a1,q1=est(m1,e); a2,q2=est(m2,e); r=q1-q2; print(f"  {nm:52s} held {100*y[m1&~st].mean():5.1f} coin {100*coin[m1&~st].mean():5.1f} stalled {100*st[m1].mean():4.1f} n {int(m1.sum()):6d}/{int(m2.sum()):6d} | {100*(a1-a2):+6.2f} ({100*np.percentile(r,2.5):+.2f} to {100*np.percentile(r,97.5):+.2f}) z {(a1-a2)/r.std():+.2f}")
print("B. the page's own test (90 seconds, zone widths), levels on the index; held means held against broken, coin from the same place")
al=np.ones(len(Q),bool); vs("levels against every price 12.5 off the fifties",L,G); vs("levels against ordinary prices, far from all",L,OR); un=(h==0)&(b==0)&(z==0)
for i,j in ((1,1),(2,2),(3,99)): vs(f"levels: held {i}{'+' if j>9 else ''} in 45 minutes against never tested",L&(h>=i)&(h<=j)&(b==0),L&un)
for i,j in ((1,1),(2,2),(3,99)): vs(f"held {i}{'+' if j>9 else ''}: levels against ordinary, same record",L&(h>=i)&(h<=j)&(b==0),G&(h>=i)&(h<=j)&(b==0))
vs("levels: broken and held before against held only",L&(h>=1)&(b>=1),L&(h>=1)&(b==0)); vs("levels: strength 40 or more against under 20",L&(SS>=40),L&(SS<20)); vs("ordinary: strength 40 or more against under 20",G&(SS>=40),G&(SS<20))
def sl(nm,m,x):
    m=m&np.isfinite(e)&np.isfinite(x); X=x[m]-x[m].mean(); Y=e[m]-e[m].mean(); u,n=np.bincount(day[m],X*Y,nd),np.bincount(day[m],X*X,nd); r=(W@u)/(W@n); print(f"  {nm:52s} n {int(m.sum())} | {100*u.sum()/n.sum():+.2f} ({100*np.percentile(r,2.5):+.2f} to {100*np.percentile(r,97.5):+.2f}) z {u.sum()/n.sum()/r.std():+.2f}")
sl("levels: fresh hold against forgotten",L&(h>=1),np.exp(-g("ageH")/15)); sl("levels: strength 0 to 100",L,SS/100); sl("levels: depth 0 to 100 %",L&(h>=1),g("D"))
print("  strength printed, levels:"," | ".join(f"{lo}-{hi}: held {100*y[m&~st].mean():.1f} coin {100*coin[m&~st].mean():.1f} n {int(m.sum())}" for lo,hi in ((0,20),(20,40),(40,60),(60,101)) for m in [L&(SS>=lo)&(SS<hi)]))
