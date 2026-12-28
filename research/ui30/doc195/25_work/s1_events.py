"""Agent 25, check of agent 01: the account's money from the engine's EVENT LOG alone (lots, prices, printed result), not from the ledgers."""
import hdr, json, glob, re, math, collections, sys
sys.stdout.reconfigure(encoding="utf-8")
P="D:/ApexOptions/data/paper/"; LOT=65
def fee(q,v,buy,d): return 1.18*(20*math.ceil(q/(3510 if d<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
rows=[]; names=collections.OrderedDict()
for p in sorted(glob.glob(P+"events_20??-??-??.jsonl")):
    d=p[-16:-6]
    for l in open(p,encoding="utf-8"):
        j=json.loads(l); x=j.get("x","")
        if j.get("k")=="SYSTEM" and "champion" in x: names.setdefault(d,[]).append((j["t"],re.search(r"champion (\S+)",x).group(1),re.search(r"capital \D*([\d,]+)",x).group(1)))
        if j.get("k")!="EXIT": continue
        m=re.match(r"(CE|PE) (\d+) (\d+) lots . ([\d.]+) . ([\d.]+) = ([+\-][\d.]+) pts / \D*?([+\-][\d,]+)",x)
        if not m: print("cannot read",d,x[:140]); continue
        q=int(m.group(3))*LOT; a,b=float(m.group(4)),float(m.group(5)); pr=int(m.group(7).replace(",",""))
        t=re.search(r"account after charges \D*?([+\-][\d,]+\.\d+)",x)
        net=float(t.group(1).replace(",","")) if t else (b-a)*q-fee(q,a*q,1,d)-fee(q,b*q,0,d)
        rows.append(dict(d=d,t=j["t"],q=q,a=a,b=b,printed=pr,gross=(b-a)*q,net=net,real=bool(t)))
bad=[r for r in rows if abs(r["gross"]-r["printed"])>1.01]
print("sales in the log",len(rows),"on",len({r["d"] for r in rows}),"days; printed result differs from lots x 65 x price by over 1 rupee:",len(bad),[(r["d"],r["t"],r["printed"],round(r["gross"],1)) for r in bad[:6]])
print("true-fill sales",sum(r["real"] for r in rows))
D=collections.OrderedDict(); [D.__setitem__(r["d"],D.get(r["d"],0)+r["net"]) for r in rows]
def show(n,rs):
    D={}
    for r in rs: D[r["d"]]=D.get(r["d"],0)+r["net"]
    print(f"{n:22s} sales {len(rs)} up {sum(r['net']>0 for r in rs)} down {sum(r['net']<0 for r in rs)} sum {sum(r['net'] for r in rs):,.2f}; days up {sum(v>0 for v in D.values())} of {len(D)}")
inf=("2026-11-02","2026-11-09")
show("all",rows); show("2 and 9 Nov",[r for r in rows if r["d"] in inf]); show("other 44",[r for r in rows if r["d"] not in inf])
for m in("10","11","12"): show("month "+m,[r for r in rows if r["d"][5:7]==m])
show("9 Nov to 22 Dec",[r for r in rows if "2026-11-09"<=r["d"]<="2026-12-22"])
G=collections.OrderedDict(); [G.__setitem__(r["d"],G.get(r["d"],0)+r["printed"]) for r in rows]
print("printed rupees, 9 Nov to 22 Dec: days lost",sum(v<0 for d,v in G.items() if "2026-11-09"<=d<="2026-12-22"),"sum",sum(v for d,v in G.items() if "2026-11-09"<=d<="2026-12-22"))
s=sum(D.values()); print("17 Nov",round(D["2026-11-17"],2),"= %.1f %% of the total"%(100*D["2026-11-17"]/s),"; without it",round(s-D["2026-11-17"],2))
prod=1.; [prod:=prod*(1+v/1e5) for v in D.values()]; print("document basis, 1 lakh carried by day returns:",round(1e5*prod))
print("names on each day:"); 
for d,v in names.items():
    if len(set(n for _,n,_ in v))>1 or d in inf or d=="2026-10-29": print("  ",d,v)
print("days with a name",len(names),"days with sales but no name",[d for d in D if d not in names]); print("every start capital 100,000:",all(v[0][2]=="100,000" for v in names.values()))
json.dump(rows,open("events_rows.json","w"))
