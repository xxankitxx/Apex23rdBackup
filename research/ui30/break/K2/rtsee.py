# prints what the card showed against the page's own clock: rtsee.py NAME [tab] [from HH:MM:SS] [to] [keys]
import json,sys
P="D:/ApexOptions/research/ui30/break/K2/logs/"
n=sys.argv[1]; tab=sys.argv[2]; a,b=sys.argv[3],sys.argv[4]; keys=sys.argv[5].split(",")
clock=None; acts=[]
for l in open(P+n+".jsonl",encoding="utf-8"):
    d=json.loads(l)
    if "act" in d: print("   ---",d["act"],"at",round(d["at"],1),"clock",clock); continue
    if d.get("tab")!=tab: continue
    for e in d.get("fr",[]):
        if e[1]=="clock": clock=e[2]
        if e[1] in keys and clock and a<=clock<=b: print(clock,round(e[0]%1000,2),e[1],"|",(e[2] or "").encode("ascii","replace").decode()[:120])
