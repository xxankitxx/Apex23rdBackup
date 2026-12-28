"""Written before any result was seen.
Q1 On 24 Dec, how often did each six-row grade show (every recorded second)?
Q2 Rebuild the FLAT call (its six readings: evidence, forecast, side now, side watch, premium held up, lab) once a
   minute for the call and the put from readings_DAY.jsonl + the evidence second at or up to 5 s before it.
   Count: states; minute-to-minute changes of state; minutes where the total and the six-row balance
   point opposite ways (both at least 5 from zero). No outcome is tested here (agent 02 does that)."""
import json,re,sys,bisect,collections
sys.stdout.reconfigure(encoding="utf-8")
D="2026-12-24"; C=collections.Counter
ev=[];gr=C();heldg=C()
for l in open(f"data/evidence/{D}.jsonl",encoding="utf-8"):
    r=json.loads(l)
    t=r["at"]
    if not 1798083900<=t<=1798106400: continue        # 09:15 to 15:30
    rd=r["reading"]
    g="halted" if r.get("halted") else rd[3]+(" (no score)" if rd[2] is None and rd[3]!="Insufficient evidence" else "")
    gr[g]+=1
    if r.get("trade"): heldg[g]+=1
    d={}
    if not r.get("halted"):
        d[r["contract"][1]]=(rd[0],rd[1])
        if r.get("other"): d[r["other"]["contract"][1]]=tuple(r["other"]["reading"][:2])
    ev.append((t,d,bool(r.get("trade"))))
def pc(c): n=sum(c.values()); return {k:f"{v} ({100*v/n:.0f}%)" for k,v in c.most_common()}
print("Q1 all seconds",pc(gr)); print("Q1 held seconds",pc(heldg))
T=[e[0] for e in ev]
st=C();opp=C();n=C();chg=0;pairs=0;prev={};both=C();ex=[]
for l in open(f"data/paper/readings_{D}.jsonl",encoding="utf-8"):
    r=json.loads(l)
    if r["held"]: prev={};continue
    i=bisect.bisect_right(T,r["ts"])-1
    if i<0 or r["ts"]-T[i]>5 or not ev[i][1]: prev={};n["no evidence second"]+=1;continue
    row={}
    for s in("CE","PE"):
        o="PE" if s=="CE" else "CE"; v={}
        e=ev[i][1].get(s)
        if e and e[1]>=25: v["evidence"]=max(-1,min(1,e[0]/e[1]))
        f=(r["forecast"] or {}).get(s)
        if f and f["up"] is not None and f["down"] is not None: v["forecast"]=max(-1,min(1,(f["up"]-f["down"])/.25))
        w=r["now"]
        if w: v["sidenow"]=0 if w["side"] not in("CE","PE") else (1 if w["side"]==s else -1)*min(4,abs(w["score"]))/4
        w=(r["watch"] or {}).get(s)
        if w in("clear","away","unsettled"): v["watch"]={"clear":1,"away":-1,"unsettled":0}[w]
        p=r["premium"]
        if p and (p[s] or p[o]): v["premium"]=0 if p[s] and p[o] else .5 if p[s] else -.5
        m=re.search(r"(no lean|(slight|clear) lean (up|down))",str(r["lab"]),re.I)
        if m: v["lab"]=0 if not m[2] else (1 if (m[3].lower()=="up")==(s=="CE") else -1)*(1 if m[2].lower()=="clear" else .5)
        k=len(v); tot=100*sum(v.values())/k if k else None
        b="none" if k<3 else "TAKE" if tot>=20 else "STAY AWAY" if tot<=-20 else "TAKE CHEAPER"
        row[s]=b; st[b]+=1; n["count %d of 6"%k]+=1
        if s in prev:
            pairs+=1; chg+=prev[s]!=b
        if b!="none" and "evidence" in v and abs(tot)>=5 and abs(e[0])>=5:
            opp["opposite" if tot*e[0]<0 else "same"]+=1
            if tot*e[0]<0 and b!="TAKE CHEAPER": ex.append((r["t"],s,b,round(tot),round(e[0],1)))
    both[row["CE"]+" / "+row["PE"]]+=1; prev=row
print("Q2 states (minute-sides)",pc(st)); print("changes",chg,"of",pairs); print("sign",pc(opp))
print("call / put",pc(both)); print(dict(n)); print(len(ex),ex[:12])
