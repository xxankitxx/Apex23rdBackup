# agent 07: is the saved "yesterday" file wrong after the 24 Dec restart? Route: the engine's OWN morning records (sr_in on trades, strikes file), not the tape
import hdr; from hdr import *
sv=json.load(open(R+"data/learning/strike_levels.json",encoding="utf-8")); print("saved day",sv["day"],"contracts",len(sv["levels"]))
lv=sv["levels"]; d=json.load(open(R+"data/paper/2026-12-24.json",encoding="utf-8"))
hi={};lo={}
def put(k,h=None,l=None):
    if h: hi[k]=max(hi.get(k,0),h)
    if l: lo[k]=min(lo.get(k,1e9),l)
n=0
for b,x in d.items():
    if not isinstance(x,dict): continue
    for t in x.get("trades",[]):
        s=t.get("sr_in") or {}
        if not s: continue
        n+=1
        for p,lab in (s.get("res") or [])+(s.get("sup") or []):
            if lab in("day high","OR high"): put(t["key"],h=p)
            if lab in("day low","OR low"): put(t["key"],l=p)
for line in open(R+"data/paper/strikes_2026-12-24.jsonl",encoding="utf-8"):
    e=json.loads(line)
    if e["label"] in("day high","OR high"): put(e["key"],h=e["level"])
    if e["label"] in("day low","OR low"): put(e["key"],l=e["level"])
    put(e["key"],h=e["px"],l=e["px"])
bad=0;tot=0
for k in sorted(set(hi)|set(lo)):
    if k not in lv: continue
    tot+=1
    wrong=(hi.get(k,0)>lv[k]["hi"]+1e-6) or (lo.get(k,1e9)<lv[k]["lo"]-1e-6)
    bad+=wrong
    print(k[10:],"engine had seen high",hi.get(k),"low",lo.get(k),"| saved",lv[k]["hi"],lv[k]["lo"],"WRONG" if wrong else "ok")
print("trades with levels",n,"contracts compared",tot,"wrong",bad)
