import pickle,json,collections as C
Q,ch=pickle.load(open("tape24.pkl","rb")); b=C.defaultdict(lambda:[0,0])
for t,a,c,p in json.load(open("race.json")):
  for r,v in(("CE",c),("PE",p)):
    q=Q.get(f"NIFTY|OPT|2026-12-29|{int(a)}|{r}"); 
    if not q or v is None: continue
    t0=int(t); k=next((s for s in range(t0,t0-20,-1) if s in q),None)
    if not k: continue
    x=float(q[k][0]); win=0
    for s in range(t0+1,t0+900):
        if s in q:
            y=float(q[s][0])
            if y>=1.1*x: win=1;break
            if y<=.9*x: break
    z=min(4,int(v*5)); b[z][0]+=1; b[z][1]+=win
for z in sorted(b): print(f"said {z*20}-{z*20+20}%: {b[z][0]} readings, happened {100*b[z][1]/b[z][0]:.0f}%")
