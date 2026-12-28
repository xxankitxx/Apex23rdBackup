"""What the futures feed really did on 23 and 24 December, from the packets alone (no chart code).
1 how late prints are, also in a row; 2 how far stamps run ahead; 3 when the trade stamp stands still for over 5 s while quotes keep
arriving: was a trade hidden (traded quantity rose, or the last price changed)?; 4 real silences."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,sys,time,math
from collections import Counter
T=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
for dd in ('23','24'):
    ex=[json.loads(l) for l in gzip.open(f'data/fut_{dd}.jsonl.gz','rt')]
    op=(1797996600 if dd=='23' else 1798083000)+900
    assert T(op)=='09:15:00',T(op)
    held=None; px=None; ttq=0; newest=None; late=Counter(); behind=Counter(); refused=0; ahead=Counter(); n=0; lastrecv=None; silence=[]
    spells=[]; start=None; q0=None; p0=None; packs=0; samevol=0; pxmoved=0; volstill=0; stampless=0
    for r in ex:
        t,ltp,q,ltt=r[1],float(r[2]),float(r[5]),float(r[6])
        if t<op or t>op+6.25*3600: 
            if t<op and ltt>=op-900: pass
            if t<op: continue
            break
        if ltt<op: continue
        n+=1
        if lastrecv is not None and t-lastrecv>5: silence.append((T(lastrecv),round(t-lastrecv,1)))
        lastrecv=t
        a=ltt-t
        ahead['behind the clock or level' if a<=0 else 'ahead up to 1 s' if a<=1 else 'ahead 1 to 2 s' if a<=2 else 'ahead 2 to 3 s' if a<=3 else 'ahead 3 to 5 s' if a<=5 else 'ahead over 5 s']+=1
        ok=held is None or not ltt<held-2
        if not ok: refused+=1; ttq=max(ttq,q); continue
        if held is not None and ltt<held: late[held-ltt]+=1
        if newest is not None and ltt<newest: behind[newest-ltt]+=1
        # trades that leave the stamp where it was
        if held is not None and ltt==held:
            if q>ttq: samevol+=1
            if ltp!=px: pxmoved+=1
        # quiet spell of the stamp
        if held is None or ltt!=held:
            if start is not None and t-start[0]>5: spells.append((start,t,ltt,ltp,q,packs,moves))
            start=(t,ltt,ltp,max(q,ttq)); packs=0; moves=0
        else:
            packs+=1; moves+=(q>ttq)+(ltp!=px)
        held=ltt; px=ltp; ttq=max(ttq,q); newest=max(newest or ltt,ltt)
    print(f'\n{dd} Dec: futures packets in the session',n,'| refused by the feed as over 2 s old',refused)
    print('  a print older than the one before it, by how many seconds',dict(sorted(late.items())),'| older than the NEWEST seen so far',dict(sorted(behind.items())))
    print('  stamp against the laptop clock at arrival',dict(ahead.most_common()))
    print('  packets with the same trade second as the one before: volume rose',samevol,'price changed',pxmoved)
    S=[(t1-s[0],s,t1,l1,p1,q1,pk,mv) for s,t1,l1,p1,q1,pk,mv in spells]
    print('  stamp unchanged for over 5 s while packets kept coming:',len(S),'| longest',sorted((round(x[0],1) for x in S),reverse=True)[:8],'| over 10 s',sum(x[0]>10 for x in S),'over 20 s',sum(x[0]>20 for x in S))
    print('    of these with a rise in volume or a new price INSIDE the spell (a trade the stamp did not show):',sum(x[7]>0 for x in S))
    print('    price step at the end of the spell, points: median',sorted(abs(x[4]-x[1][2]) for x in S)[len(S)//2] if S else None,'largest',max((abs(x[4]-x[1][2]) for x in S),default=None))
    print('  no packet at all for over 5 s:',len(silence),silence[:12])
