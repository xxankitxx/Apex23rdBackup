"""Which opening price did the live book use? Implied by its printed edges, against the first recorded forward and the previous close. Would the trade exist with the true open?"""
import json,re,numpy as np
from apex_path import *
J=json.load(open("D:/ApexOptions/data/learning/noise_band.json")); C=dict(J["days"]); C["2026-12-24"]=J["next"]; out={}
for t in json.load(open(W+"trades.json")):
    d=t["day"]; m=int(t["trigger_time"][:2])*60+int(t["trigger_time"][3:5])-555; f,a,b=map(int,re.search(r": (\d+) outside (\d+)-(\d+)",t["why"]).groups())
    w,pc=C[d]["prof"][m],C[d]["pc"]; hi,lo=b/(1+w),a/(1-w); o=hi if abs(hi-pc)>abs(lo-pc) else lo
    if d not in out:
        z=np.load("D:/ApexOptions/data/research/fastlab/%s.npz"%d,allow_pickle=True)["fwd"].astype(float) if d<"2026-12-24" else np.array([np.nan]); i=np.flatnonzero(np.isfinite(z)); out[d]=[(int(k),round(float(z[k]),1)) for k in i[[0,5,30]]] if len(i)>30 else None
    tr=out[d][0][1] if out[d] else np.nan; up,dn=max(tr,pc)*(1+w),min(tr,pc)*(1-w); ok=(f>up) if t["rr"]=="CE" else (f<dn)
    print(d,t["time_in"],t["rr"],"ret",round(t["ret_pct"],1),"| prev close",pc,"live open implied",round(o,1),"recorded",out[d],"| true band %.0f-%.0f reading %d -> trade with true open:"%(dn,up,f),ok if tr==tr else "?")
