import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np
for d,st in [('2026-10-28',22662.25),('2026-10-22',22681.30),('2026-12-18',25709.6),('2026-11-11',25267.9),('2026-11-25',25675.85),('2026-12-10',25855.65),('2026-12-14',25989.8)]:
    D=B.day(d); s=D.spot; a=D.age[D.ix[B.SPOT]]
    print(d,'stored',st,'| 09:14:50-09:15:12',[float(round(x,1)) for x in s[890:913]],'| age',a[898:906], '| seconds >= stored-1 in open 10min:',int((abs(s[900:1500]-st)<.6).sum()),'first', next((int(i) for i in range(840,2000) if abs(s[i]-st)<.3),None))
D=B.day('2026-11-25'); i=(13-9)*3600+37*60+52; print([float(round(x,1)) for x in D.spot[i-90:i+20]]); print(D.age[D.ix[B.SPOT]][i-90:i+20])
