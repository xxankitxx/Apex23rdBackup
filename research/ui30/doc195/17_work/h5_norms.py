"""Can the usual movement come from a file the engine already keeps? data/learning/clock_norms.json holds rv5, the 5-minute realised volatility of NIFTY for every session minute."""
from f0 import *
import json
J=json.load(open("D:/ApexOptions/data/learning/clock_norms.json",encoding="utf-8")); D=J.get("days",J); print("top keys",list(J)[:6],"| days",len(D),min(D),max(D),"| fields",list(next(iter(D.values())))[:8])
rows=[]
for p in sorted(glob.glob("cases/*.npz")):
    d=p[-14:-4]
    if d not in D: continue
    v=np.array([np.nan if x is None else x for x in D[d]["rv5"]],float)[5:336]; i=np.load(p)["idx"]; rows.append((d,np.nanmean(i[:,5])*.7979,np.nanmean(v)/100/math.sqrt(252*375)*np.nanmean(i[:,1])*.7979))
r=np.array([x[1:] for x in rows]); q=r[:,0]/r[:,1]; print("days compared",len(r),"| my average minute change / the one worked out from rv5: middle %.2f, lowest %.2f, highest %.2f, spread of days %.1f %%"%(np.median(q),q.min(),q.max(),100*q.std()/q.mean()))
u=np.array([[r[max(0,i-20):i,0].mean(),r[max(0,i-20):i,1].mean()] for i in range(10,len(r))]); z=u[:,0]/u[:,1]; print("20-session averages: ratio middle %.2f, lowest %.2f, highest %.2f"%(np.median(z),z.min(),z.max()))
