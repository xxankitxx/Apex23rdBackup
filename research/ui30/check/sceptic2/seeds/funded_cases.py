import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import sys,json,random
sys.path.insert(0,'D:/ApexOptions')
from apex import config
from apex.engine import summit_entry as se, truefill as tf
random.seed(4113);D='2026-12-24';out=[]
for _ in range(2500):
    top=round(round(random.uniform(1,300)/.05)*.05,2);cash=random.choice([118631.08,100000,round(random.uniform(1000,900000),2)]);p=top;lv=[]
    for k in range(5):
        lv.append([round(p,2),65*random.randint(1,40)]);p+=.05*random.choice([1,2,5,20,60])
    first=random.choice([lv[0][1],65,130]);snap=dict(apx=[[x[0] for x in lv]],aq=[[x[1] for x in lv]],aqty=[first]);o=dict(id=0,ask=top,bid=top-.1,age=.4)
    r=se.funded_buy(o,snap,cash,D);q=tf._afford(cash,top,D)
    out.append([cash,top,lv,first,list(r) if r else None,q])
json.dump(out,open('funded_cases.json','w'));print(len(out),'cases, full fills',sum(x[4] is not None for x in out),'made smaller by dearer offers',sum(x[4] is not None and x[4][0]<x[5] for x in out))
