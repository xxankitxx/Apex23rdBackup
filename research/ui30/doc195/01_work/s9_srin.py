"""Rows that carry the option level snapshot sr_in, counted from the original day files; and for the account's own rows."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,glob,sys,re,time,gc
P="D:/ApexOptions/data/paper/"
CH={"2026-10-19":"m2.0_s0.5","2026-10-21":"spot_dc12_t12","2026-10-22":"spot_dual","2026-10-23":"spot_dual_lvl","2026-10-26":"spot_dual_lvl","2026-10-27":"spot_dual_lvl",
    "2026-10-28":"lvl_trail_re","2026-10-29":"t28_gap","2026-10-30":"c20_9x","2026-11-02":"c20_9x","2026-11-03":"c20_9x","2026-11-04":"c20_9x","2026-11-05":"c20_9x","2026-11-06":"c20_9x"}
lo=int(sys.argv[1]); days=sorted(glob.glob(P+"20??-??-??.json")); t0=time.time(); dec=json.JSONDecoder()
f=open("srin.txt","w" if lo==0 else "a")
for i,p in enumerate(days[lo:],lo):
    d=p[-15:-5]; b=open(p,"rb").read()
    full=len(re.findall(rb'"sr_in": ?\{ ?"',b)); any_=b.count(b'"sr_in"'); defect=b.count(b'"quote_defect": true')
    name=CH.get(d,"conductor"); k=b.find(b'"'+name.encode()+b'": {"name"'); n=s=qd=0
    if k<0: k=b.find(b'"'+name.encode()+b'":')
    if k>=0:
        seg=b[k+len(name)+3:].decode("utf-8").lstrip(); obj,_=dec.raw_decode(seg); del seg
        for t in obj.get("trades",[]): n+=1; s+=bool(t.get("sr_in")); qd+=bool(t.get("quote_defect"))
    print(d,name,"rows with levels",full,"field present",any_,"quote_defect",defect,"| account rows",n,"with levels",s,"defect",qd,file=f,flush=True)
    del b; gc.collect()
    if time.time()-t0>48: print("next index",i+1); break
else: print("done")
f.close()
