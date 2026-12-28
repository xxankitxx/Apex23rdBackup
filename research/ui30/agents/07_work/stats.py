import json,statistics as st
from collections import Counter
for f in('totals_minute.json','totals.json'):
    print('==',f); D=json.load(open(f))
    pool=[];why=Counter();amt=Counter();bigw=Counter()
    for k,rows in D.items():
        R=[r for r in rows if r[1] is not None]; v=[round(r[1]) for r in R]; t=[r[0] for r in R]
        ch=[(b-a) for a,b in zip(v,v[1:])]
        runs=[];s=0
        for i in range(1,len(v)+1):
            if i==len(v) or v[i]!=v[s]: runs.append(t[i-1]-t[s]+1.08); s=i
        mins={}
        for a,b in zip(t,v): mins.setdefault(int(a//60),[]).append(b)
        mv=[abs(q[-1]-p[-1]) for p,q in zip(mins.values(),list(mins.values())[1:])]
        cnt=sum(a[2]!=b[2] for a,b in zip(R,R[1:]))
        big=[]
        for a,b in zip(R,R[1:]):
            tot=b[1]-a[1]; pool.append(abs(round(b[1])-round(a[1])))
            for q in a[3]:
                x,y=a[3][q],b[3][q]
                if x!=y:
                    why[q]+=1; amt[q]+=abs(((y or 0)-(x or 0))*100/b[2])
                    if abs(tot)>=5: bigw[q+('' if x is not None and y is not None else ' in/out')]+=1
        col=lambda z:1 if z>=20 else -1 if z<=-20 else 0
        print(k,'n=%d first %d last %d low %d high %d | number unchanged %.0f%% of steps, longest still %.0f s, jumps>=5: %d, median minute change %.0f, biggest %.0f, readings count changed %d, colour changes %d'%(len(v),v[0],v[-1],min(v),max(v),100*sum(c==0 for c in ch)/len(ch),max(runs),sum(abs(c)>=5 for c in ch),st.median(mv),max(mv),cnt,sum(col(a)!=col(b) for a,b in zip(v,v[1:]))))
        print('    minute ends',[m[-1] for m in mins.values()])
    n=len(pool); print('steps',n,'0:%.0f%% 1:%.0f%% 2-4:%.0f%% 5+:%.1f%%'%tuple(100*sum(f(p) for p in pool)/n for f in(lambda p:p==0,lambda p:p==1,lambda p:2<=p<=4,lambda p:p>=5)))
    s=sum(amt.values()); print({q:(why[q],'%.0f%%'%(100*amt[q]/s)) for q in why}); print('jumps of 5+',bigw)
