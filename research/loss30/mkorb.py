import sys,os; sys.path.insert(0,'D:/ApexOptions/research/shadow30/agents/17_work'); os.chdir('D:/ApexOptions/research/shadow30/agents/17_work')
src=open('b1.py').read()
from b1 import *
O=[]
for d in DAYS:
    for a in rebuild(d,lag=1):
        if a[3]: k,rr=a[3].split('|'); O.append(dict(book='orb_right',day=d,dir=a[1],rr=rr,strike=float(k),cost=float(a[4]),a=int(a[7]+1),z=int(a[5]),reason=a[6]))
pickle.dump(O,open('D:/ApexOptions/research/loss30/orb_right.pkl','wb')); print(len(O))
