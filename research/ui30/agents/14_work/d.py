import json,re,collections
for d in ('2026-12-23','2026-12-24'):
    C=collections.Counter();n=0;hp=0;h=0;nb=[]
    for l in open(f'D:/ApexOptions/data/evidence/{d}.jsonl',encoding='utf8'):
        i=l.find('"reading":[')
        if i<0:continue
        r=json.loads(l[i+10:l.find(']',i)+1]);n+=1
        if r[1]>=25:
            C['covered']+=1;C['pending']+=r[5] is True
            C['net>=35']+=abs(r[0])>=35
            C['interval clears 35']+=(r[0]-(100-r[1])>=35 or r[0]+(100-r[1])<=-35)
        if '"trade":[' in l: h+=1; hp+=('"peers":{' in l)
    print(d,n,dict(C),'held',h,'with peers',hp)
