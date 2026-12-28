"""The engine's own event log for each day: which book it called the champion (the account), and the account's ENTRY / EXIT lines."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,glob,re,csv,collections
P="D:/ApexOptions/data/paper/"
exp={}
for p in sorted(glob.glob(P+"events_20??-??-??.jsonl")):
    d=p[-16:-6]; champ=[]; ex=[]; en=[]; other=[]
    for line in open(p,encoding="utf-8"):
        try: j=json.loads(line)
        except Exception: continue
        k,x=j.get("k"),j.get("x","")
        if "champion" in x.lower() and k!="LEARN": champ.append((j.get("t"),k,x[:150]))
        elif k=="LEARN" and "champion" in x: champ.append((j.get("t"),k,x[:110]))
        if k=="ENTRY": en.append((j["t"],x))
        if k=="EXIT": ex.append((j["t"],x))
    exp[d]=dict(champ=champ,entries=en,exits=ex)
    caps=[re.search(r"capital .([\d,\.\-]+)",x) for _,x in ex]
    last=[c.group(1) for c in caps if c]
    print("==",d,"entries",len(en),"exits",len(ex),"last capital",last[-1] if last else None)
    for c in champ: print("    ",c)
json.dump(exp,open("events_account.json","w"),indent=0)
