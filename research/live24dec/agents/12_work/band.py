"""Was the band used live the right one? Printed edges of every live trade against the band rebuilt for that day (file 'days') and against a band up to 6 days old."""
import os,sys,json,re,numpy as np
os.environ["APEX_PORT"]="9620"; sys.path.insert(0,r"D:\ApexOptions")
W="D:/ApexOptions/research/live24dec/agents/12_work/"
J=json.load(open("D:/ApexOptions/data/learning/noise_band.json")); T=json.load(open(W+"trades.json")); C=J["days"]; ds=sorted(C)
print("next: asof",J["next"]["asof"],"frm",J["next"]["frm"])
for t in T:
    m=int(t["trigger_time"][:2])*60+int(t["trigger_time"][3:5])-555; f,a,b=map(int,re.search(r": (\d+) outside (\d+)-(\d+)",t["why"]).groups()); d=t["day"]
    s=[]
    c=dict(C); c["next"]=J["next"]
    use=[x for x in ds if x<=d][-6:] + (["next"] if d>ds[-1] else [])
    for x in use:                      # which stored band explains the printed width best: up/dn = max(o,pc)(1+w), min(o,pc)(1-w)
        w,pc=c[x]["prof"][m],c[x]["pc"]; hi,lo=b/(1+w),a/(1-w)      # these must be {open, prev close}
        s.append((x[-5:],round(min(abs(hi-pc),abs(lo-pc)),1)))
    print(d,t["trigger_time"],a,b,"gap of implied previous close from stored one, by band date:",s)
