# Do the trades that arrive out of order carry another price than the one already held? Every futures packet of both days, the feed's own rule.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,collections,pathlib
H=pathlib.Path(__file__).resolve().parent
for dd in ('23','24'):
    ltt=px=None; late=collections.Counter(); other=[]; refused=0; refOther=0; n=0; newest=None; byStamp={}; clash=0
    for l in gzip.open(H/f'data/fut_{dd}.jsonl.gz','rt',encoding='utf-8'):
        r=json.loads(l); n+=1; t,p=r[6],r[2]            # exchange second of the trade, price
        if ltt is not None:
            if int((t+19800)//86400)<int((ltt+19800)//86400): continue
            if t<ltt-2:
                refused+=1; refOther+= p>0 and p!=px; continue
            if t<ltt:
                late[round(ltt-t)]+=1
                if p>0 and p!=px: other.append((round(ltt-t),px,p))
        if p>0: px=p
        ltt=t
    d=[abs(a-b) for _,a,b in other]
    print(dd,'packets',n,'late and taken',sum(late.values()),dict(late),'with another price than the one held',len(other),'largest difference',max(d,default=0),'refused',refused,'of them another price',refOther)
