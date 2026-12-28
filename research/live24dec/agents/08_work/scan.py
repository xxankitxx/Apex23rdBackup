"""Agent 08: one streaming pass over today's tape (part 1 or 2). Per price message keeps only: receive time, token number, kind (quote/depth), exchange time.
Also every 'reg' (contract list) with its time, and every non-price line kind count. Output: scan_<part>.npz + reg_<part>.json. Rule set before looking: a gap = more than 5 s."""
import gzip,json,re,sys,zlib,ctypes,datetime as dt,collections,array,numpy as np
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
part=sys.argv[1]; p=r'D:\ApexOptions\data\ticks\2026-12-24'+('' if part=='1' else '.p2')+'.jsonl.gz'
base=dt.datetime(2026,12,24,tzinfo=dt.timezone(dt.timedelta(hours=5,minutes=30))).timestamp()
rx=re.compile(rb',(\d{10}),[^,\]]*\]\}\s*$'); T=array.array('d'); K=array.array('H'); X=array.array('i'); ids={}; reg=[]; kinds=collections.Counter()
try:
    for l in gzip.open(p,'rb'):
        if l[:9]!=b'{"k":"p",':
            k=l[6:l.find(b'"',6)].decode(); kinds[k]+=1
            if k in('reg','meta'): d=json.loads(l); reg.append((k,int(d['t'])/1e9-base,d['d']))
            continue
        t=int(l[13:32])/1e9-base; j=l.find(b'"d":["',30)
        if j<0: kinds['p?']+=1; continue
        e=l.find(b'"',j+6); tk=l[j+6:e]; i=ids.setdefault(tk,len(ids))
        if tk[:3]==b'4.2': x=int(l[e+2:e+12]) if l[e+2:e+12].isdigit() else 0
        else: m=rx.search(l); x=int(m.group(1)) if m else 0
        T.append(t); K.append(i); X.append(int(x-base) if x else -1)
except (EOFError,OSError,zlib.error) as e: print('tape ends damaged:',type(e).__name__,e)
np.savez_compressed(f'scan_{part}.npz',t=np.array(T),k=np.array(K),x=np.array(X),ids=np.array([a.decode() for a in ids]))
json.dump(reg,open(f'reg_{part}.json','w')); print(part,len(T),'price lines',dict(kinds),'regs',[(k,round(t),len(d)) for k,t,d in reg],'first',T[0],'last',T[-1])
