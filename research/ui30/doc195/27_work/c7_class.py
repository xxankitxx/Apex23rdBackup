# agent 07: old class against the patched class on the recorded option prices of one day. Is view() the same? What new or lost breaks? Time per price? Size of the saved state?
import hdr; from hdr import *
import importlib.util,pickle; import numpy as np
SP,day,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); sys.path.insert(0,R)
import apex.engine
def mod(name,path):
    s=importlib.util.spec_from_file_location("apex.engine."+name,path);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
A=mod("sl_old",R+"apex/engine/strike_levels.py");B=mod("sl_new",SP+"/t07/apex/engine/strike_levels.py")
z=np.load(R+f"research/books25dec/px/{day}.npz");K=[str(k) for k in z["keys"]];base=int(z["base"])
want=collections.Counter(json.loads(l)["key"] for l in open(R+f"data/paper/strikes_{day}.jsonl",encoding="utf-8"))
ks=[k for k,_ in want.most_common() if k in K][:n]; a=A.StrikeLevels(day,prior={});b=B.StrikeLevels(day,prior={}); ta=tb=0;ea=[];eb=[];bad=0;checks=0;cnt=0;extra=0
P={k:z["a"][K.index(k),:,0].astype(float) for k in ks};G={k:z["age"][K.index(k)] for k in ks}
for i in range(900,900+22500):
    t=base+i;hm=9*60+(i//60)            # the archive starts at 09:00
    for k in ks:
        px=float(P[k][i])
        if not(px>0) or G[k][i]>1.5: continue
        px=round(px,2);cnt+=1
        c=time.perf_counter();x=a.add(t,k,px,hm);d=time.perf_counter();y=b.add(t,k,px,hm);e=time.perf_counter();ta+=d-c;tb+=e-d
        ea+=[(v["key"],v["dir"],v["level"],v["label"],v["t"]) for v in x or []];eb+=[(v["key"],v["dir"],v["level"],tuple(v["names"]),v["t"],v["ev"]) for v in y or []]
        if i%97==0:
            u,v=a.view(k,px,t),b.view(k,px,t);checks+=1;extra+="or_so_far" in v;v.pop("or_so_far",None);bad+=u!=v
print(day,"contracts",len(ks),"prices",cnt,"| time a price, old and new",round(1e6*ta/cnt,1),round(1e6*tb/cnt,1),"millionths of a second | view() compared",checks,"different",bad,"(range still running in",extra,")")
br=[e for e in eb if e[5]=="break"];gr=[e for e in eb if e[5]!="break"]
O={(k,d,l,t) for k,d,l,_,t in ea};N={(k,d,l,t) for k,d,l,_,t,_2 in eb};B0={(k,d,l,t) for k,d,l,_,t,e2 in eb if e2=="break"}
print("old records",len(ea),"one price at one second",len(O),"| new: breaks",len(br),"range grows",len(gr),"| old ones still there",len(O&N),"gone",len(O-N),"as 'range grows'",len((O&N)-B0),"| new breaks that the old class did not write",len(B0-O),collections.Counter(n for k,d,l,ns,t,e2 in br if (k,d,l,t) not in O for n in ns[:1]).most_common(5))
c=time.perf_counter();raw=pickle.dumps(b.dump() if hasattr(b,"dump") else b.s,4);print("state of",len(b.s),"contracts",len(raw),"bytes, saved in",round(1e3*(time.perf_counter()-c),2),"ms")
q=B.StrikeLevels(day,prior={});q.load(pickle.loads(raw));print("state after a round trip the same:",q.s==b.s)
