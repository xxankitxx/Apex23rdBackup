import json,sys,collections as C,datetime as D
sys.path.insert(0,"D:/ApexOptions")
import importlib.util
sp=importlib.util.spec_from_file_location("imp","D:/ApexOptions/apex/engine/impulse.py");m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
IST=D.timezone(D.timedelta(hours=5,minutes=30))
import pickle; Q,ch=pickle.load(open("tape24.pkl","rb"))
S={k:v[0] for k,v in Q["NIFTY|SPOT"].items() if v[0]}
ep=lambda s:int(D.datetime.fromisoformat("2026-12-24T"+s).replace(tzinfo=IST).timestamp())
w=m.ImpulseWindow(2700); hi=lo=None; last=None; st=C.Counter(); near=C.Counter(); out=[]
prev=None
for s in range(ep("09:15:00"),ep("15:29:00")):
    if s in S:last=S[s];lt=s
    if last is None or s-lt>5: st["no price"]+=1; continue
    w.add(s,last)
    if s<=ep("10:00:00"): hi=max(hi or last,last); lo=min(lo or last,last)
    v=w.view(); 
    if not v["ok"]: k="window short"
    elif v["rng"]<60: k="move too small (<60)"
    else:
        r=(v["hi"]-last)/v["rng"] if v["d"]>0 else (last-v["lo"])/v["rng"]
        k="pullback <25%" if r<.25 else "pullback 25-50%" if r<.5 else "in zone 50-78%" if r<=.78 else "beyond 78%"
    st[k]+=1
    if s>ep("10:00:00"): 
        near["below low" if last<lo else "above high" if last>hi else "inside, within 15 of an edge" if min(last-lo,hi-last)<15 else "inside"]+=1
    if s%900==0: out.append((D.datetime.fromtimestamp(s,IST).strftime("%H:%M"),last,round(v["rng"],1),v["d"],k))
T=sum(st.values()); print({k:f"{100*n/T:.0f}%" for k,n in st.most_common()},T); T=sum(near.values()); print("OR",hi,lo,{k:f"{100*n/T:.0f}%" for k,n in near.most_common()})
for o in out: print(*o)
for day in("2026-12-23","2026-12-24"):
    c=C.Counter(); 
    for l in open(f"D:/ApexOptions/data/paper/events_{day}.jsonl",encoding="utf-8"): c[json.loads(l)["k"]]+=1
    print(day,c.most_common())
print("spot",len(S),"range",min(S.values()),max(S.values()))
# heavyweights: fresh share and agreement with the future over 15 s (weights: approximate, from the page's own list below)
import re
src=open("D:/ApexOptions/apex/config.py",encoding="utf-8").read()
eq=[k for k in Q if k.endswith("|EQ")]
base=range(ep("09:16:00"),ep("15:29:00"))
f=Q["NIFTY|FUT"]
def ser(k):
    out={};last=None;lt=0
    for s in range(ep("09:15:00"),ep("15:29:00")):
        if s in Q[k] and Q[k][s][0]: last=float(Q[k][s][0]);lt=s
        out[s]=(last,s-lt) if last else (None,9e9)
    return out
SE={k:ser(k) for k in eq}; F=ser("NIFTY|FUT")
for k in sorted(eq): print(k,"older than 5 s:",round(100*sum(1 for s in base if SE[k][s][1]>5)/len(base),1),"%", end="; ")
pickle.dump((SE,F),open("hw.pkl","wb"),protocol=4)
