"""See RULE.md. Live trades 9 Nov to 24 Dec against Bank Nifty index prices from the tapes (idx/*.csv), and random entries on the same tapes."""
import json,csv,glob,os,collections,time,numpy as np,warnings; warnings.simplefilter("ignore")
R="D:/ApexOptions/"; rng=np.random.default_rng(16); NS=22501; NM={-1:"against",0:"mixed",1:"with",9:"too early"}
I={}
for f in sorted(glob.glob("idx/*.csv")):
    d=os.path.basename(f)[:10]; e=I.setdefault(d,{'B':[],'N':[]})
    for l in open(f):
        k,t,o,p=l.strip().split(","); e[k].append((int(t),float(o),float(p)))
def t0(d): return int(time.mktime((int(d[:4]),int(d[5:7]),int(d[8:]),9,15,0,0,0,0)))
G={}
for d,e in I.items():
    r={}
    for k in 'BN':
        a=np.array(e[k]); t=a[:,0]-t0(d); x=np.searchsorted(t,np.arange(NS),side="left")-1   # last value strictly before the second
        v=np.where((x>=0),a[np.maximum(x,0),2],np.nan); age=np.arange(NS)-t[np.maximum(x,0)]; v[age>120]=np.nan; r[k]=v
        op=a[(t>=5)&(a[:,1]>0),1]; r[k+'o']=op[0] if len(op) else np.nan; r[k+'f']=a[np.searchsorted(t,0),2]
    G[d]=r
def st(d,s,c):
    g=G[d]; b,o=g['B'],g['Bo']; a=np.sign(b[s]-o)*c; f=lambda n: np.sign(b[s]-b[s-n])*c if s-n>=0 and np.isfinite(b[s]-b[s-n]) else 9
    x5,x15=f(300),f(900); return [9 if x5==9 or not np.isfinite(a) else (a if a==x5 else 0),x15]
K={(r["day"],r["book"],r["time_in"]):r for r in csv.DictReader(open(R+"research/live23dec/K/trades.csv"))}; T=[]; miss=collections.Counter()
for r in map(json.loads,open(R+"data/learning/days.jsonl",encoding="utf-8")):
    if r["book"] not in("apex_edge","spot_orb45") or r["day"]<"2026-11-09": continue
    pj=json.load(open(R+f"data/paper/{r['day']}.json",encoding="utf-8")).get(r["book"]); src=pj if isinstance(pj,list) else (pj or {}).get("trades") or []
    for t in r["trades"]:
        m=[s for s in src if s.get("time_in")==t["time_in"] and s.get("key")==t["key"]]; m=m[0] if m else {}
        if r["day"] not in G: miss[r["day"]]+=1; continue
        h,mi,s=map(int,t["time_in"].split(":")); q=int((m.get("trigger_t") or m.get("t_in") or t0(r["day"])+h*3600+mi*60+s-33300)-t0(r["day"])); c=1 if t["key"].endswith("CE") else -1
        k=K.get((r["day"],r["book"],t["time_in"])); x=float(k["net_ret"]) if k else t["net_pct"] if t.get("net_pct") is not None else t["ret_pct"]-.51
        T.append(dict(day=r["day"],b=r["book"],at=t["time_in"],q=q,c=c,x=x,rule=t["ret_pct"],s=st(r["day"],q,c),pair=bool(k) or r["day"]=="2026-12-24",key=t["key"][-8:],net=k is not None))
D=sorted(G); half=D[len(D)//2]; print("days",len(D),D[0],D[-1],"second half from",half,"trades",len(T),"no tape:",dict(miss))
# random entries: at the money, same exits
RET={}
for d in D:
    p=R+f"data/research/fastlab/{d}.npz"
    if not os.path.exists(p): continue
    z=np.load(p); O=z["opt"].astype(float); Ks=list(z["K"].astype(float)); a=np.full((2,376),np.nan)
    for m in range(5,331):
        s=m*60; sp=G[d]['N'][s]
        if not np.isfinite(sp): continue
        k=round(sp/50)*50.
        if k not in Ks: continue
        for j in (0,1):
            o=O[:,Ks.index(k),j]; mid=o.mean(1); e=o[s+1,1]
            if not e>5: continue
            w=mid[s+2:s+1802]; H,L=w>=e*1.2,w<=e*.9; h=np.argmax(H) if H.any() else 9**6; l=np.argmax(L) if L.any() else 9**6; w=w[np.isfinite(w)]
            if len(w): a[j,m]=(100*(w[-1]/e-1) if h==l else 20. if h<l else -10.)-.51
    RET[d]=a; del O,z
def rnd(L,Q,g):
    v=[]
    for t in L:
        m=t['q']//60; y=[RET[d][0 if t['c']>0 else 1,m] for d in RET if (d>=half)==(t['day']>=half) and st(d,m*60,t['c'])[Q]==g]; y=[u for u in y if np.isfinite(u)]
        if y: v.append(np.mean(y))
    return np.mean(v) if v else np.nan
def gap(L,Q):
    dd=collections.defaultdict(lambda:[0,0,0,0])
    for t in L:
        if t['s'][Q]==9: continue
        e=dd[t['day']]; o=0 if t['s'][Q]==-1 else 2; e[o]+=t['x']; e[o+1]+=1
    a=np.array(list(dd.values()),float); q=a[rng.integers(0,len(a),(4000,len(a)))].sum(1); f=lambda v:v[...,0]/v[...,1]-v[...,2]/v[...,3]
    return "against minus the rest %+.2f (%+.2f to %+.2f)"%(f(a.sum(0)),*np.nanpercentile(f(q),[2.5,97.5]))
for Q in (0,1):
    print("\n=====","D1 open+5 min" if Q==0 else "D2 last 15 min")
    for nm,f in (("ALL TRADES OF BOTH BOOKS",lambda t:1),("the pair account only",lambda t:t['pair']),("Pullback",lambda t:t['b']=='apex_edge'),("Opening range",lambda t:t['b']=='spot_orb45')):
        for hn,hf in (("both",None),("first half",False),("second half",True)):
            L=[t for t in T if f(t) and (hf is None or (t['day']>=half)==hf)]; print(nm,hn,"trades",len(L),"|",gap(L,Q))
            for g in (-1,0,1,9):
                M=[t for t in L if t['s'][Q]==g]; x=np.array([t['x'] for t in M])
                if len(x): print("   %-9s n %3d lost %3d (%.0f %%) won %3d mean %+.2f sum %+.0f | wins above 10 %%: %d"%(NM[g],len(x),(x<=0).sum(),100*(x<=0).mean(),(x>0).sum(),x.mean(),x.sum(),(x>10).sum()),"" if g==9 else "| random %+.2f"%rnd(M,Q,g))
print("\ntoday")
for t in sorted(T,key=lambda t:t['q']):
    if t['day']!="2026-12-24": continue
    g=G[t['day']]; q=t['q']; b,n=g['B'],g['N']
    print(t['b'],t['at'],t['key'],"%+.1f %%"%t['rule'],"D1",NM[t['s'][0]],"D2",NM[t['s'][1]],"| Bank Nifty open",g['Bo'],"first 09:15",g['Bf'],"now",b[q],"from open %+.0f, 5 min %+.0f, 15 min %s"%(b[q]-g['Bo'],b[q]-b[q-300],"%+.0f"%(b[q]-b[q-900]) if q>=900 else "too early"),"| next 1,2,5,10,15,30 min",["%+.0f"%(b[q+60*k]-b[q]) for k in(1,2,5,10,15,30)],"| Nifty from open %+.0f, 5 min %+.0f; next 5, 30 min %+.0f %+.0f"%(n[q]-g['No'],n[q]-n[q-300],n[q+300]-n[q],n[q+1800]-n[q]))
json.dump([{k:(str(v) if k in('day','b','at','key') else float(v) if not isinstance(v,list) else [float(u) for u in v]) for k,v in t.items()} for t in T],open("live_trades.json","w"))
