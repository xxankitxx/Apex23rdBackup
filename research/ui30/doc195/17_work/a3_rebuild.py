"""Part 1c: the document's cases of a few days rebuilt from the one-second prices with my own code, to see that every reading ends before the purchase."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,csv,sys
day=sys.argv[1]; R=[]
with open("D:/ApexOptions/docs/195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv",encoding="utf-8-sig",newline="") as f:
    R=[r for r in csv.DictReader(f) if r["session"]==day]
z=np.load(f"D:/ApexOptions/research/books25dec/px/{day}.npz"); K=list(map(str,z["keys"])); A=z["a"]; AG=z["age"]; base=int(z["base"]); bad={k:0 for k in ("mid","width","dist","range","path","touch second","reached or not")}; n=0; cache={}
for r in R:
    j=K.index(r["key"]); s=int(float(r["level_epoch"]))-base
    if j not in cache:
        b,a=np.round(A[j,:,1].astype(float),2),np.round(A[j,:,3].astype(float),2); q,u=A[j,:,2],A[j,:,4]; ok=(AG[j]==0)&(b>0)&(a>=b)&(q>0)&(u>0)&(a<=1.05*b); cache[j]=(np.where(ok,(a+b)/2,np.nan),np.where(ok,a-b,np.nan))
    m,sp=cache[j]; sec=np.arange(s-60,s); sec=sec[np.isfinite(m[sec])]           # only seconds BEFORE the purchase second
    p=m[sec]; ch=[]
    for k,x in enumerate(sec):                                                       # change against the last quote at least 5 s older (within 7 s)
        e=[y for y in range(k) if sec[y]<=x-5]
        if e and x-sec[e[-1]]<=7: ch.append(abs(p[k]-p[e[-1]]))
    w=max(.10,sp[sec[-1]],float(np.median(ch))); L=float(r["level"]); g=1 if r["side"]=="support" else -1; d=g*(p[-1]-L)/w; n+=1
    aft=np.arange(s+1,s+91); aft=aft[np.isfinite(m[aft])]; hit=aft[g*(m[aft]-L)/w<=1]
    bad["mid"]+=abs(p[-1]-float(r["prior_mid"]))>.006; bad["width"]+=abs(w-float(r["width"]))>.002; bad["dist"]+=abs(d-float(r["distance_w"]))>.02; bad["range"]+=abs((p.max()-p.min())/w-float(r["range_w"]))>.02; bad["path"]+=abs(np.abs(np.diff(p)).sum()/w-float(r["churn_w"]))>.05
    if r["outcome"]=="censored": continue
    mine=len(hit)>0; bad["reached or not"]+=mine!=(r["outcome"]!="untouched"); bad["touch second"]+=bool(mine and r["contact_s"] and int(hit[0]-s)!=int(r["contact_s"]))
print(day,"cases",n,"differences",bad)
