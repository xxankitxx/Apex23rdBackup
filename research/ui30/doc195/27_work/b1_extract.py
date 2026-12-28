import hdr; from hdr import *
import pickle
dd=sys.argv[1]; f=R+f"data/evidence/2026-12-{dd}.jsonl"; rows=[]; bad=0; T0=time.time()
with open(f,"rb") as h:
    for line in h:
        try: r=json.loads(line)
        except Exception: bad+=1; continue
        v=(r.get("votes") or [None]*6)[4]
        rows.append((r["at"],r["worker"],r["sequence"],r["received"],r.get("gaps"),r.get("ageRejected"),bool(r["trade"]),bool(r["halted"]),r["contract"],r["detail"][4],v,r.get("levels"),r.get("skipped"),r.get("recovery"),"votes" in r,r["reading"],r["detail"]))
pickle.dump(rows,open(f"ev{dd}.pkl","wb"),protocol=5); print(dd,len(rows),"bad",bad,round(time.time()-T0,1),"s",os.path.getsize(f"ev{dd}.pkl")>>20,"MB")
