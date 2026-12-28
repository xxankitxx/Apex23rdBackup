"""the same two comparisons on the record restated with today's 10 % stop"""
import today_rule
import page,numpy as np
from page import rows
for h in(30,60,120):
    for c in("0-2","2-5",">5","red","not red"):
        x=[r for r in rows if r["h"]==h and (r["c"]==c or c=="red" and r["c"]!="not red")]
        print(h,c,"n",len(x),"counted %.1f"%np.mean([r["y"] for r in x]),"page %.1f"%np.mean([r["pg"] for r in x]),"gap 95 %% days %.0f to %.0f"%page.rng_([(r["t"].day,r["y"]-r["pg"]) for r in x])[:2])
exec(open("adds.py",encoding="utf-8").read().replace("471 earlier sessions","EARLIER"))
