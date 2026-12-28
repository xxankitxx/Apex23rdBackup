"""Usable one-second quotes inside every holding interval, and the account's recorded bid/ask against the archive."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,csv,json,math,time,sys,collections,glob
Z="D:/ApexOptions/research/books25dec/px/"
acc={(x["day"],x["row"]):x for x in json.load(open("account2.json"))}
CH={"2026-10-19":"m2.0_s0.5","2026-10-21":"spot_dc12_t12","2026-10-22":"spot_dual","2026-10-23":"spot_dual_lvl","2026-10-26":"spot_dual_lvl","2026-10-27":"spot_dual_lvl",
    "2026-10-28":"lvl_trail_re","2026-10-29":"t28_gap","2026-10-30":"c20_9x","2026-11-02":"c20_9x","2026-11-03":"c20_9x","2026-11-04":"c20_9x","2026-11-05":"c20_9x","2026-11-06":"c20_9x"}
rows=collections.OrderedDict()
with open("all_trades.csv",encoding="utf-8") as f:
    for r in csv.DictReader(f): rows.setdefault(r["day"],[]).append((r["book"],r["row"],r["key"],float(r["t_in"]),float(r["t_out"]) if r["t_out"] else None,float(r["hold_s"]),float(r["qty"])))
C=collections.Counter(); A=collections.Counter(); noend=0; out=[]; t0=time.time(); keysz=0
for d,tr in rows.items():
    z=np.load(Z+d+".npz",allow_pickle=False); keys={k:i for i,k in enumerate(map(str,z["keys"]))}; a=z["a"]; age=z["age"]; base=int(z["base"]); keysz+=len(keys)
    with np.errstate(invalid="ignore"):
        ok=(age==0)&(a[:,:,1]>0)&(a[:,:,3]>=a[:,:,1])&(a[:,:,2]>0)&(a[:,:,4]>0)&(a[:,:,3]<=a[:,:,1]*1.05)
    cs=np.concatenate([np.zeros((len(ok),1),np.int32),np.cumsum(ok,1,dtype=np.int32)],1)
    for b,row,key,ti,to,h,q in tr:
        if to is None: to=ti+h; noend+=1
        i=math.floor(ti)-base; j=math.floor(to)-base
        if key not in keys: s="no contract"
        else:
            lo,hi=max(i+1,0),min(j,ok.shape[1])
            s="no complete second" if hi<=lo else ("observed" if cs[keys[key],hi]-cs[keys[key],lo]>0 else "no usable quote")
        C[s]+=1
        if b==CH.get(d,"conductor"):
            A[s]+=1; x=acc[(d,row)]; k=keys.get(key); g=dict(day=d,row=row,time_in=x["time_in"],qty=q)
            if k is not None:
                for nm,sec,rec,col,sz in(("in",i,x["ask"],3,4),("out",j,x["bid"],1,2)):
                    w=[(abs(float(a[k,s2,col])-rec),float(a[k,s2,col]),float(a[k,s2,sz]),float(age[k,s2]),s2-sec) for s2 in(sec-1,sec,sec+1) if 0<=s2<a.shape[1] and a[k,s2,col]==a[k,s2,col]]
                    if w: m=min(w); g.update({nm+"_rec":rec,nm+"_arch":round(m[1],2),nm+"_diff":round(m[0],2),nm+"_units":m[2],nm+"_age":m[3]})
            out.append(g)
    del a,age,ok,cs,z
    if time.time()-t0>55: print("slow",d); 
print("all rows",dict(C),"account",dict(A),"rows with no exit clock",noend,"contracts",keysz,"files",len(glob.glob(Z+"*.npz")),round(time.time()-t0,1),"s")
json.dump(out,open("arch.json","w"))
for nm in("in","out"):
    v=[g for g in out if nm+"_diff" in g]; df=np.array([g[nm+"_diff"] for g in v]); 
    print(nm,"rows",len(v),"recorded price equals the archive within a second (<=0.051):",int((df<=.051).sum()),"over 0.5:",int((df>.5).sum()),"max",df.max(),"| displayed units cover the whole order:",sum(g[nm+"_units"]>=g["qty"] for g in v))
