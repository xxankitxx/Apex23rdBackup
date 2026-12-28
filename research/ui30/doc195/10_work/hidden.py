"""In a quiet spell (the trade stamp the engine holds stands still for over 5 s, packets keep coming): did a trade go by?
The quantity of the trade that opened the spell is reported in the next packet, about a second later, so only a rise more than 2.5 s after the
start counts. A packet the feed refused as too old still carries the price of a real trade: is it another price than the held one?"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,time
T=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
for dd in ('23','24'):
    ex=[json.loads(l) for l in gzip.open(f'data/fut_{dd}.jsonl.gz','rt')]
    op=(1797996600 if dd=='23' else 1798083000)+900
    held=px=start=None; top=0; S=[]; cur=None
    for r in ex:
        t,ltp,q,ltt=r[1],float(r[2]),float(r[5]),float(r[6])
        if t<op or ltt<op or t>op+22500: continue
        ok=held is None or not ltt<held-2
        if ok and ltt!=held:
            if cur and t-cur['t']>5 : cur['len']=t-cur['t']; cur['step']=abs(ltp-px); S.append(cur)
            cur=dict(t=t,vol=0,late=0,price=0,refused=0,otherpx=0,far=0,gap=0,last=t,n=0,bid=0)
        else:
            cur['gap']=max(cur['gap'],t-cur['last']); cur['n']+=1
            if t-cur['t']>2.5:
                cur['vol']+=max(0,q-top)
                if ok and ltp!=px: cur['price']+=1
                if not ok:
                    cur['refused']+=1
                    if ltp!=px: cur['otherpx']+=1; cur['far']=max(cur['far'],abs(ltp-px))
        cur['last']=t; top=max(top,q)
        if ok: held=ltt; px=ltp
    S=[s for s in S if s['gap']<=5]
    H=[s for s in S if s['vol']>0 or s['price']>0]
    print(f"\n{dd} Dec: spells of over 5 s with packets coming all the time: {len(S)}, together {sum(s['len'] for s in S)/60:.1f} min, longest {max(s['len'] for s in S):.1f} s")
    print('  a trade certainly went by unseen (volume rose later than 2.5 s, or the price changed under the same stamp):',len(H),f"= {100*len(H)/len(S):.0f} %")
    print('  volume rose:',sum(s['vol']>0 for s in S),'| price changed under the same stamp:',sum(s['price']>0 for s in S),'| packets refused as too old:',sum(s['refused']>0 for s in S),'spells, with another price than the held one:',sum(s['otherpx']>0 for s in S),'| largest difference, points',max(s['far'] for s in S))
    for lo,hi in ((5,6),(6,8),(8,12),(12,20),(20,60)):
        A=[s for s in S if lo<s['len']<=hi]; 
        if A: print(f"    {lo:>2} to {hi:<2} s: {len(A):>4} spells, unseen trade in {sum(s in H for s in A):>4}, price step at the end: median {sorted(s['step'] for s in A)[len(A)//2]:.1f}, largest {max(s['step'] for s in A):.1f} points")
