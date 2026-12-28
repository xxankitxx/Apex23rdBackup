# 1-second last quotes of the panels' instruments on 24 Dec from the recorded ticks (read only)
import gzip,json,pickle,time
D="D:/ApexOptions/data/ticks/2026-12-24"; t0=time.time()
want={}; Q={}; chains=[]
pre='{"k":"p","t":'
def num(x):
    try:return float(x)
    except Exception:return None
for part in (".jsonl.gz",".p2.jsonl.gz"):
    try:
        with gzip.open(D+part,"rt",encoding="utf-8") as f:
            for l in f:
                if l.startswith('{"k":"p"'):
                    i=l.find('"d":["'); j=l.find('"',i+6); tok=l[i+6:j]
                    key=want.get(tok)
                    if key is None: continue
                    r=json.loads(l); d=r["d"]; s=int(r["t"]/1e9)
                    n=len(d)
                    if n==23: v=(d[2],d[6],d[8],num(d[15]),num(d[16]),num(d[14]),num(d[12]))
                    else: v=(d[2],num(d[6]),num(d[8]),None,None,num(d[12]) if n>12 else None,None)
                    Q.setdefault(key,{})[s]=v+(num(d[-1]),)
                elif l.startswith('{"k":"reg"'):
                    for x in json.loads(l)["d"]:
                        k=x["key"]
                        if x["kind"] in("eq","spot","fut") or (x["kind"]=="opt" and "2026-12-29" in k and 25150<=x["strike"]<=25600) or x["kind"]=="sfut":
                            want[x["token"]]=k
                elif l.startswith('{"k":"chain"'):
                    r=json.loads(l); chains.append((r["t"]/1e9,r["d"]))
    except EOFError: print("part ends early",part)
pickle.dump((Q,chains),open("tape24.pkl","wb"),protocol=4)
print(len(Q),{k:len(v) for k,v in list(Q.items())[:6]},len(chains),round(time.time()-t0))
