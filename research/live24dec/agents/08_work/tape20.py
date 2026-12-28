"""Agent 08: tape prices of the 20 extra contracts, exchange time 12:30:00 to 12:33:28, for the overlap check. Low priority, one streaming pass, stops at the end of the window."""
import gzip,json,zlib,ctypes,datetime as dt
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
base=dt.datetime(2026,12,24,tzinfo=dt.timezone(dt.timedelta(hours=5,minutes=30))).timestamp(); lo=b'{"k":"p","t":%d'%int((base+45000-5)*1e9)
tok={x['token']:x['key'] for x in json.load(open('extra20.json'))}; T={}
try:
    for l in gzip.open(r'D:\ApexOptions\data\ticks\2026-12-24.jsonl.gz','rb'):
        if l[:9]!=b'{"k":"p",' or l[:32]<lo: continue
        d=json.loads(l)['d']; k=tok.get(d[0])
        if k and isinstance(d[2],(int,float)) and isinstance(d[-2],int) and d[-2]-base>=45000: T.setdefault(k,{})[int(d[-2]-base)]=float(d[2])
except (EOFError,OSError,zlib.error) as e: print('tape end:',type(e).__name__)
json.dump(T,open('tape20.json','w')); print(len(T),'contracts',sum(map(len,T.values())),'seconds')
