# Builds claims.csv from rows_a/b/c.txt and tests that no line of document 195 (or of the limits in 195N) is left out.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes
_k=ctypes.windll.kernel32; _k.GetCurrentProcess.restype=ctypes.c_void_p; _k.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
_k.SetPriorityClass(_k.GetCurrentProcess(),0x4000)
import csv,re,sys,collections
sys.stdout.reconfigure(encoding="utf-8")
R="D:/ApexOptions/"; O=R+"research/ui30/doc195/"; H=O+"24_work/"
DOC=open(R+"docs/195_FULL_PERIOD_TRADES_AND_DYNAMIC_LEVELS_25DEC.md",encoding="utf-8").read().split("\n")
DN=open(R+"docs/195N_CALCULATIONS_25DEC.md",encoding="utf-8").read().split("\n")
KIND={"N":"number","C":"code fault","J":"judgement","P":"proposal","I":"instruction"}
K={
"K1":"193 l.9: 13,281 of 23,332 different trades lost; 192 l.4: 43,860 closes; 191 l.4: 50,756 closes (other days, other way to call two trades the same)",
"K2":"193 l.21: 6,751 losers (51 %) were never 1 % up (other test: 1 % up, not above cost for one second)",
"K3":"193 l.23-24: 1,358 of 13,281 losers (10 %) were 5 % up; 194 l.240: 65 of 186 account losses, 24 of them 10 % up (rule prices, no data check)",
"K4a":"190 l.41: 46 of 99 lost; 192 l.129 and 193 l.156: 36 of 76 (other period, no data check)",
"K4b":"190 l.42: 16 of 47 lost; 192 l.136 and 193 l.159: 14 of 32; 192 l.27: 16 of 32 with the right range. The data check flatters this book",
"K4c":"192 l.255 and 193 l.296: 109 of 177 lost (30 days, no data check)",
"K4d":"190 l.45 and 193 l.226: 11 of 26 lost (no data check)",
"K4e":"190 l.44: 89 of 156 lost; 193 l.214: 90 of 156 (no data check)",
"K4f":"193 l.255: 107 of 164 lost (other period)",
"K5":"192 l.255 and apex/config.py 735: 17 of 30 days LOST (other days, rule prices; the bridge is in 195/01)",
"K6":"194 l.137: 310 rows, 186 lost, 123 won, +104,292.50 (before charges, without 23 and 24 Dec)",
"K7":"194 l.18: 28 candidate rows for the same two dates",
"K8":"194 l.242: 35 of 71 earlier winners reached -5 % (rule price; only 71 had a saved low)",
"K9":"187 l.90: a trade costs 0.51 % (spread 0.22, charges 0.29); here the older 326 carry no spread. At offer and bid the total is +91,531 (195/01)",
"K10":"none: 187 l.88, 189 l.49 and 193 l.113 test rules for waiting, find no gain, and agree",
"K11":"192 l.32 and l.136, 191 l.9: the 8 Dec 10:09:01 trade (+92.8 %) exists only because the opening range was WRONG that day; repaired from 28 Dec. 195 does not say so",
"K12":"none: 191 l.48-49 gives the same trade in per cent (+17.4 to -11.1)",
"K14":"none: ui30/doc194/09 counts 106 of 220 right for another question (does the page's level name the side)",
"K15":"BUILD l.8 and 190 l.27: the score's formula and weights stay (owner, 24 Dec)",
"K16":"BUILD l.2 and l.22: no long text, at most 60 words and 40 numbers on the first screen",
"K17":"BUILD l.9 names three switches that are off; the code has five, this one included. 195 is right",
"K18":"BUILD l.9: next-book fill prices, five bids and more fields at the signal are NOT built",
"K19":"none: 194 l.35 and l.41 give the same 3,500 and 8,140",
"K20":"none: 191 l.148 says the same (63 % of orders are larger than the best price shows)",
"K21":"192 l.63: moved levels did as well as real ones; 192 l.266: a room-to-level rule separates nothing",
"K21b":"none direct: 187 l.118, 30 readings with open interest, volume and volatility gave no entry rule (another question)",
"K21c":"none direct: 190 l.54, a Bank Nifty rule would have refused both winners and kept both losers (another question)",
}
B={
"B04":"yes: app.js 2660-2714, live-card.js 180-186 (best and giveback of the trade and of the day, from 195/04)",
"B05":"yes: live-card.js 135 (break-even price and charges, from 195/05)",
"B07":"no; ready: 07_work/1_levels.patch (names and record only, no trade reads it)",
"B08c":"no; ready: 08_work/08_card.patch",
"B08w":"no; ready: 08_work/08_word.patch (\"strength\" becomes \"score weight\")",
"B10":"partly: a repair stands in insight-levels.js, switched off (insight-model.js 11); it needs 10_work/1_tests_right.patch and 2_reading_stays.patch, both ready",
"B11a":"no; ready: 11_work/11_zones_added.patch (adds facts, changes no point)",
"B11b":"no; ready, switched off: 11_work/11_zones_switch.patch (changes points)",
"B12a":"no; ready: 12_work/fix/a_held_pair.patch",
"B12b":"no; ready, switched off: 12_work/fix/b_held_place.patch (0.07 points)",
"B13":"no; ready: 13_work/doc195_13.patch",
"B17":"no; function ready, not on the page: 17_work/chance_reached.js",
"B22":"no; ready: 22_work/22_level_picture.patch",
}
DASH={"N":"no: a count or a fact, nothing to build","J":"no: an opinion, nothing to build","I":"no: a rule for the work, nothing to build"}
rows=[];err=[];sec=None;used=collections.Counter()
for fn in ("rows_a.txt","rows_b.txt","rows_c.txt"):
    for i,l in enumerate(open(H+fn,encoding="utf-8").read().split("\n"),1):
        if not l.strip(): continue
        if l.startswith("## "): sec=l[3:].strip(); continue
        f=l.split("¦")
        if len(f)!=6: err.append(f"{fn}:{i} has {len(f)} fields: {l[:80]}"); continue
        ln,k,a,s,c,b=[x.strip() for x in f]
        if k not in KIND: err.append(f"{fn}:{i} kind {k}")
        if b=="-":
            if k in "CP": err.append(f"{fn}:{i} code fault or proposal without a state: {s[:60]}")
            b=DASH.get(k,"?")
        m=re.match(r"(B\d+[a-z]?)\b",b)
        if m:
            if m.group(1) not in B: err.append(f"{fn}:{i} unknown {m.group(1)}")
            else: b=B[m.group(1)]+b[len(m.group(1)):]
        m=re.fullmatch(r"K\d+[a-z]?",c)
        if m:
            used[c]+=1
            if c not in K: err.append(f"{fn}:{i} unknown {c}")
            else: c=K[c]
        if c=="-": c="none found"
        n195=sec.startswith("195N")
        src=DN if n195 else DOC
        if not src[int(ln)-1].strip(): err.append(f"{fn}:{i} line {ln} is empty in the document")
        if n195 and s.startswith("195N: "): s=s[6:7].upper()+s[7:]
        a="none (answered in 24.md)" if a=="none" else a
        rows.append([len(rows)+1,("195N:" if n195 else "")+ln,sec,s,KIND[k],a,c,b,""])
order={}
for r in rows: order.setdefault(r[2],len(order))
rows.sort(key=lambda r:(order[r[2]],int(r[1].split(":")[-1])))              # stable: inside a section by line
for i,r in enumerate(rows,1): r[0]=i
LEAD={173:"heading of a list",257:"leads to the formula in 260",292:"leads to the table in 296",318:"leads to the formula in 321",322:"second line of the formula in 321"}
# completeness: every line that says something must have a row
have=set(r[1] for r in rows)
miss=[];code=False;prev=""
for n,l in enumerate(DOC,1):
    t=l.strip()
    if t.startswith("```"): code=not code; continue
    if not t or n in (1,3) or t.startswith("#"): continue
    if re.fullmatch(r"\|[\s:\-|]+\|",t): continue                          # table rule
    nx=DOC[n].strip() if n<len(DOC) else ""
    if t.startswith("|") and re.fullmatch(r"\|[\s:\-|]+\|",nx): continue      # table head
    if str(n) not in have and n not in LEAD: miss.append((n,t[:90]))
for n,l in enumerate(DN[:17],1):
    t=l.strip()
    if t and not t.startswith("#") and f"195N:{n}" not in have: miss.append((f"195N:{n}",t[:90]))
print("errors",len(err)); [print("  ",e) for e in err]
print("lead-ins without a claim of their own",LEAD); print("lines without a row",len(miss)); [print("  ",m) for m in miss]
print("codes never used:",[k for k in K if not used[k]])
if err: sys.exit(1)
with open(O+"claims.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["no","line","section","statement","kind","agent","contradicts","already built today","outcome"]); w.writerows(rows)
back=list(csv.reader(open(O+"claims.csv",encoding="utf-8-sig",newline="")))
assert len(back)==len(rows)+1 and all(len(r)==9 for r in back) and all(r[8]=="" for r in back[1:]) and all(all(r[:8]) for r in back[1:])
print("rows",len(rows))
mine=[l.split("¦") for l in open(H+"mine.txt",encoding="utf-8").read().split("\n") if l.strip()]
free=[r for r in rows if r[5].startswith("none")]; out=[]
for r in free:
    m=[x for x in mine if x[0]==r[1].split(":")[-1] and r[3].startswith(x[1])]
    if len(m)!=1: print("MY VERDICT MISSING OR DOUBLE",r[1],r[3][:60],len(m)); continue
    out.append([r[0],r[1],r[3],m[0][2],m[0][3]])
if len(mine)!=len(out): print("verdicts without a row",len(mine)-len(out))
with open(H+"my_verdicts.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["no","line","statement","verdict","proof"]); w.writerows(out)
print("my verdicts",len(out),dict(collections.Counter(x[3] for x in out)))
c=collections.OrderedDict()
for r in rows: c.setdefault(r[2],collections.Counter())[r[4]]+=1
for s,v in c.items(): print(f"{sum(v.values()):4d}  {s:44s} "+", ".join(f"{k} {n}" for k,n in v.items()))
print("kinds",dict(collections.Counter(r[4] for r in rows)))
ag=collections.Counter()
for r in rows:
    for x in ([ "none"] if r[5].startswith("none") else re.split(r",\s*",r[5])): ag[x]+=1
print("agents",dict(sorted(ag.items())))
print("nobody:",len([1 for r in rows if r[5].startswith("none")]))
st=collections.Counter()
for r in rows:
    if r[4] in ("code fault","proposal","instruction"):
        b=r[7]; st[(r[4],"yes" if b.startswith("yes") else "partly" if b.startswith("partly") else "no, patch or function ready" if "ready" in b else "rule" if "a rule for the work" in b else "no")]+=1
for k,v in sorted(st.items()): print("  ",k,v)
print("contradictions named in",len([1 for r in rows if not r[6].startswith("none")]),"rows")
dup=collections.Counter(r[3] for r in rows); print("same words twice:",[d for d,n in dup.items() if n>1])
print("longest statement",max(len(r[3]) for r in rows))
