# Every stretch in which the futures' last-trade stamp stood still for over 5 s while quotes kept coming: did the day's traded quantity,
# the price, the best bid or ask move during it?
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from collections import Counter
from rebuild import load,T
def q(a,p): a=sorted(a); return a[min(len(a)-1,int(p*len(a)))] if a else None
for dd in ('23','24'):
    day,op,E,P=load(dd); P=[r for r in P if r[6]>=op and r[1]<=op+6.25*3600]
    print('==',day,'packets',len(P),'| packets a second',round(len(P)/22500,2),'| whole-second stamps',round(100*sum(float(r[6]).is_integer() for r in P)/len(P),1),'%')
    # table price/stamp like the feed: a packet up to 2 s older still replaces
    cur=None; st=[]; S=[]
    for r in P:
        if cur is not None and r[6]<cur-2: pass
        else:
            if cur is None or r[6]!=cur:
                if st: S.append((cur,st))
                cur=r[6]; st=[]
        st.append(r)
    S.append((cur,st))
    old=[(c,s) for c,s in S if s[-1][1]-c>5 or (S.index((c,s)) if False else 0)]
    moved=Counter(); jump=[]; share=[]
    total=P[-1][5]-P[0][5]; inq=0
    for k,(c,s) in enumerate(S):
        end=S[k+1][1][0][1] if k+1<len(S) else s[-1][1]
        if end-c<=5: continue
        late=[r for r in s if r[1]-c>5]
        tq=max(r[5] for r in s)-s[0][5]; px=len({r[2] for r in s})>1; b=len({(r[8],r[9]) for r in s})>1
        nxt=S[k+1][1][0][5]-max(r[5] for r in s) if k+1<len(S) else 0
        moved[('quantity rose' if tq>0 else 'quantity still','bid/ask moved' if b else 'bid/ask still')]+=1
        inq+=max(0,tq); jump.append(nxt)
    n=sum(moved.values()); print('  stretches over 5 s by the laptop clock',n,dict(moved))
    print('  day volume',total,'| traded inside those stretches without a new stamp',inq,f'({100*inq/total:.2f}%)','| first packet after: quantity p50/p90/max',q(jump,.5),q(jump,.9),max(jump))
    allj=[b[5]-a[5] for a,b in zip(P,P[1:]) if b[5]>a[5]]
    print('  a packet that brings new quantity, all day: p50/p90',q(allj,.5),q(allj,.9),'| packets that bring none',round(100*sum(b[5]<=a[5] for a,b in zip(P,P[1:]))/(len(P)-1),1),'%')
    lagn=[s[0][1]-c for c,s in S]; print('  a new stamp is already this old when it arrives: p10/p50/p90/p99',[round(q(lagn,p),2) for p in (.1,.5,.9,.99)])
