"""Prints the tables of the report from the saved csv files (no hand copying)."""
import csv,collections
T=collections.defaultdict(dict)
for r in csv.DictReader(open("judge_table.csv",encoding="utf-8")): T[r["price"],r["part"]].setdefault(r["window"],[]).append((int(r["promised in 100"]),float(r["seen in 100"]),float(r["low"]),float(r["high"]),int(r["cases"]),int(r["days"])))
print("| December, 10 minutes | "+" | ".join(str(p) for p in range(5,100,10))+" | widest gap in any window |"); print("|---|"+"---:|"*11)
for k in [("option","all"),("option","up"),("option","down"),("option","calls"),("option","puts"),("option","ordinary days"),("option","expiry days"),("NIFTY","all"),("NIFTY","up"),("NIFTY","down"),("NIFTY","ordinary days"),("NIFTY","expiry days")]:
    w=max(((x[1]-x[0],n) for n,v in T[k].items() for x in v),key=lambda q:abs(q[0])); print("| %s, %s | "%k+" | ".join("%.0f"%x[1] for x in T[k]["10 min"])+" | %+.0f (%s) |"%(round(w[0]),w[1]))
for k in (("option","all"),("NIFTY","all"),("option","expiry days"),("option","ordinary days")): print(k,{n:"mean %.1f widest %+.1f"%(sum(abs(x[1]-x[0]) for x in v)/10,max((x[1]-x[0] for x in v),key=abs)) for n,v in T[k].items()},"cases at 10 min",T[k]["10 min"][0][4:])
print("all parts and windows: widest gap",max(((abs(x[1]-x[0]),k,n,x) for k,v in T.items() for n,l in v.items() for x in l)),"| gaps over 5:",sum(abs(x[1]-x[0])>5 for v in T.values() for l in v.values() for x in l),"of",sum(len(l) for v in T.values() for l in v.values()))
for f in ("years_nifty.csv","years_option.csv"):
    R=list(csv.DictReader(open(f,encoding="utf-8"))); c=[k for k in R[0] if k.startswith("seen")]; key=[k for k in ("period","part") if k in R[0]][0]
    for u in dict.fromkeys(r["usual"] for r in R):
        g=[(float(r[k])-int(k.split()[2]),r[key],r["minutes"]) for r in R if r["usual"]==u for k in c]; print(f,"|",u,"| widest",max(g,key=lambda x:abs(x[0])),"| all, 10 min",[r[k] for r in R if r["usual"]==u and r[key]=="all" and r["minutes"]=="10" for k in c])
