"""Compares the recovered one-second prices with our own tape in the seconds both have: 12:33:00-12:33:27 and 12:50:34-12:51:00.
A recovered second is right when its low..high holds the tape's last price of that second (by the exchange's own trade time, which the tape also holds; OFF widens it to seconds beside it).
Then writes one combined file with the gap seconds only, marked as recovered."""
import gzip,json,os,glob,zlib,ctypes,datetime as dt,numpy as np,pandas as pd
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
R=r'D:\ApexOptions'; D='2026-12-24'; base=dt.datetime(2026,12,24,tzinfo=dt.timezone(dt.timedelta(hours=5,minutes=30))).timestamp(); s=lambda h,m,x:h*3600+m*60+x
tok={x['token']:x['key'] for x in json.load(open(R+r'\data\instruments.json',encoding='utf-8'))['items']}; T={}; import sys; OFF=eval(sys.argv[1]) if len(sys.argv)>1 else (0,)
def eat(p,a,b):
    try:
        for l in gzip.open(p,'rb'):
            if l[:9]!=b'{"k":"p",': continue
            t=int(l[13:32])/1e9-base
            if t<a: continue
            if t>b: break
            d=json.loads(l)['d']; k=tok.get(d[0]) if isinstance(d,list) else None
            if k and len(d)>2 and isinstance(d[2],(int,float)) and isinstance(d[-2],int):
                tt=int(d[-2]-base)
                if a<=tt<=b: T.setdefault(k,{}).setdefault(tt,[]).append((t,float(d[2])))
    except (EOFError,OSError,zlib.error): pass
eat(R+rf'\data\ticks\{D}.jsonl.gz',s(12,33,0),s(12,33,28)); eat(R+rf'\data\ticks\{D}.p2.jsonl.gz',s(12,50,34),s(12,51,0))
G0,G1=s(12,33,28),s(12,50,33); rows=[]; allg=[]
for f in sorted(glob.glob(R+rf'\data\recovered\{D}\*.parquet')):
    b=os.path.basename(f)[:-8]
    if b.startswith('ALL'): continue
    df=pd.read_parquet(f); key=next((k for k in tok.values() if k.replace('|','_')==b),b)
    if not len(df): rows.append((key,0,0,0,0)); continue
    t=pd.to_datetime(df.datetime); sec=(t.dt.hour*3600+t.dt.minute*60+t.dt.second).to_numpy(); o,h,l,c=(pd.to_numeric(df[k]).to_numpy() for k in('open','high','low','close'))
    m={int(q):i for i,q in enumerate(sec)}; n=ok=0; dev=[]
    for q,v in T.get(key,{}).items():
        px=v[-1][1]; z=[m[q+j] for j in OFF if q+j in m]
        if not z: continue
        n+=1; lo,hi=min(l[z]),max(h[z]); ok+=lo-1e-6<=px<=hi+1e-6; dev.append(max(0,lo-px,px-hi)/px*1e4)
    g=(sec>G0)&(sec<G1); rows.append((key,int(g.sum()),n,ok,max(dev,default=0))); q=df[g].copy(); q.insert(0,'key',key); q['source']='broker 1-second history, fetched 24 Dec after the 12:33 shutdown'; allg.append(q)
A=pd.concat(allg,ignore_index=True); A.to_parquet(R+rf'\data\recovered\{D}\ALL_gap_123328_125033.parquet')
import collections; K=collections.defaultdict(list)
for r in rows: K['stock/stock future' if r[0].split('|')[1] in('EQ',) or (r[0].endswith('FUT') and 'NIFTY' not in r[0]) else 'option' if 'OPT' in r[0] else 'index/future'].append(r)
for k,v in K.items(): print(k,len(v),'contracts | empty',[r[0] for r in v if not r[1]],'| gap seconds with a trade, median',np.median([r[1] for r in v]),'| overlap seconds',sum(r[2] for r in v),'inside',sum(r[3] for r in v),'worst miss (hundredths of a %%) %.1f'%max(r[4] for r in v))
print('rows',len(A)); 
for r in rows:
    if r[0] in('NIFTY|SPOT','NIFTY|FUT','INDIAVIX|SPOT','NIFTY|OPT|2026-12-29|25350|CE','NIFTY|OPT|2026-12-29|25350|PE'): print(r)
