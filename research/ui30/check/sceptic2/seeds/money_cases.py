# 6,000 random cases answered by the ENGINE's own functions (summit_entry.fees, sweep; truefill._afford), for the calculator to answer again.
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import sys,json,random
sys.path.insert(0,'D:/ApexOptions')
from apex import config
from apex.engine import summit_entry as se, truefill as tf
random.seed(4112);D='2026-12-24';out=dict(fees=[],sweep=[],afford=[])
print('lot',config.LOT_SIZE,'slices(1755)',config.slices(1755,D),'slices(1756)',config.slices(1756,D),'slices(65)',config.slices(65,D))
for _ in range(2000):
    q=config.LOT_SIZE*random.randint(1,400);px=round(random.uniform(.05,900),2 if random.random()<.7 else 4);b=random.random()<.5
    out['fees'].append([q,q*px,b,se.fees(q,q*px,b,D)])
for _ in range(2500):
    buy=random.random()<.5;top=round(random.uniform(1,400)/.05)*.05;top=round(top,2);p=top;lv=[]
    for k in range(5):
        lv.append([round(p,2),random.choice([65,130,195,650,1300,20])*random.randint(1,8)]);p+=(1 if buy else -1)*.05*random.randint(1,4)
    r=random.random()
    if r<.06:lv[random.randint(0,4)][0]=0
    elif r<.10:lv[random.randint(1,4)][0]=lv[0][0]
    elif r<.14:lv[random.randint(0,4)][1]=0
    seen=top+(random.choice([.05,-.05,.01,.02]) if random.random()<.12 else 0);first=lv[0][1] if random.random()<.5 else random.choice([0,65,130,650,5000])
    q=65*random.randint(1,60);px,sz,qt=('apx','aq','aqty') if buy else ('bpx','bq','bqty')
    snap={px:[[x[0] for x in lv]],sz:[[x[1] for x in lv]]}
    has=random.random()<.8
    if has:snap[qt]=[first]
    out['sweep'].append([lv,q,buy,seen,first if has else None,se.sweep(snap,0,q,buy,seen)])
for _ in range(1500):
    cash=random.choice([round(random.uniform(500,400000),2),round(random.uniform(1e6,5e7),2)]);px=round(random.uniform(.5,700)/.05)*.05 if random.random()<.8 else random.uniform(.5,700);px=round(px,2) if random.random()<.8 else px
    out['afford'].append([cash,px,tf._afford(cash,px,D)])
json.dump(out,open('money_cases.json','w'));print({k:len(v) for k,v in out.items()})
