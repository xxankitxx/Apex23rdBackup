import hdr, json, glob, re, collections, math, sys
sys.stdout.reconfigure(encoding='utf-8'); P="D:/ApexOptions/data/paper/"
def fee(q,v,buy,d): return 1.18*(20*math.ceil(q/(3510 if d<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
via=collections.Counter(); first={}; allvia=[]; oct29=[]
for p in sorted(glob.glob(P+"events_20??-??-??.jsonl")):
    d=p[-16:-6]
    for l in open(p,encoding="utf-8"):
        j=json.loads(l)
        if j.get("k") in ("ENTRY","EXIT") and d=="2026-10-29": oct29.append((j["t"],j["k"],j["x"][:120]))
        if j.get("k")=="EXIT":
            m=re.search(r"via (\S+)",j["x"]); b=m.group(1) if m else "(own)"; via[b]+=1; first.setdefault(b,d); allvia.append((d,b))
pair=[x for x in allvia if x[1] in("apex_edge","spot_orb45")]
print("sales by source book:",via.most_common(8)); print("from the pair:",len(pair),"first",pair[0] if pair else None)
print("29 Oct:",*oct29,sep="\n   ")
T=json.load(open("acct_trades.json")); inf=("2026-11-02","2026-11-09"); s=0
for t in T:
    a=float(t["fe"]) if t["fe"] else t["ask"]; b=float(t["fx"]) if t["fx"] else t["bid"]; q=t["q"]; v=(b-a)*q-fee(q,a*q,1,t["d"])-fee(q,b*q,0,t["d"]); s+=v*(t["d"] not in inf)
print("exports only at the recorded ask and bid:",round(s,2))
