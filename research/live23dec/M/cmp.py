import json,os
H=os.path.dirname(os.path.abspath(__file__))
import sys; name=sys.argv[1]
R={x["day"]:x for x in map(json.loads,open(H+f"/out/{name}.jsonl"))}
L={}
for d in map(json.loads,open(r"D:\ApexOptions\data\learning\days.jsonl",encoding="utf-8")):
    if d["book"] in("apex_edge","spot_orb45") and "2026-11-09"<=d["day"]<="2026-12-23": L.setdefault((d["day"],d["book"]),[]).extend(d["trades"])
c=lambda i:f"{(33300+i)//3600:02d}:{(33300+i)%3600//60:02d}:{i%60:02d}"
for b in("apex_edge","spot_orb45"):
  for d in sorted(R):
    l=[(t["time_in"],t["key"].split("|")[-1],int(float(t["key"].split("|")[-2])),t["ret_pct"],t["reason"][:16]) for t in L.get((d,b),[])]
    s=[(c(t["i"]+1),t["rr"],int(t["K"]),t["ret"],t["why"]) for t in R[d][b+":path"]]
    bl=[(c(x[0]),x[1],x[2][14:42]) for x in R[d][b+":blocked"]]
    print(d,b,"exp" if R[d]["exp"]==d else "");
    for x in l: print("   live",*x)
    for x in s: print("       sim",*x)
    if bl: print("       blocked",bl[:6])
