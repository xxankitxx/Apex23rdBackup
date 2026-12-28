"""What the pair's own band count would say at 30, 40, 50 s if it started there, against what happened (record restated with today's stop; and 471 earlier sessions at 30 s)."""
import today_rule
from page import *
import csv
for h in(30,40,50,60):
    g=defaultdict(list)
    for t in L:
        if not ok(t): continue
        v=at(t,h)
        if v is None: continue
        k=np.where(t.t<=h)[0]; q=100*(t.b[k[-1]]/(fl(t.m['entry_ask']) or t.paid)-1); p=round(100*SO.predict(tbl['weights'],t.book,60,q,t.m['expiry']==t.day),1); b=own['bands'][min(4,int(p/20))]
        g[b['lo']].append((t.day,100.*(t.net>0),b['happened'],100*own['books'][t.book]['won']/own['books'][t.book]['n']))
    allz=[z for v in g.values() for z in v]
    print(h,'s:',' | '.join(f"page would say {g[lo][0][2]:.0f}: happened {np.mean([z[1] for z in g[lo]]):.0f} of 100 ({len(g[lo])} trades)" for lo in sorted(g)),'|| squared error band',round(np.mean([(y-b)**2 for _,y,b,_ in allz])/100,2),'book share',round(np.mean([(y-s)**2 for _,y,_,s in allz])/100,2),'gain and 95 %',[round(float(x),2) for x in (np.mean([((y-s)**2-(y-b)**2)/100 for _,y,b,s in allz]),*rng_([(d,((y-s)**2-(y-b)**2)/100) for d,y,b,s in allz])[:2])])
g=defaultdict(list)
for r in csv.DictReader(open('hist_marks.csv')):
    if r['v30']=='': continue
    p=round(100*SO.predict(tbl['weights'],r['book'],60,float(r['v30'])+.30,bool(int(r['zero']))),1); g[own['bands'][min(4,int(p/20))]['happened']].append(float(r['net'])>0)
print('earlier sessions at 30 s:',' | '.join(f"page would say {k:.0f}: happened {100*np.mean(v):.0f} ({len(v)})" for k,v in sorted(g.items())))
