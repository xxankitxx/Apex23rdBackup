"""Agent 08: copy of recover_check.py for the second gap. Overlap = 14:47:00 to 14:48:04 and 14:50:33 to 14:51:29, by the exchange's own trade time (the tape's receive clock ran ~1.9 s slow).
Right = the recovered second's low..high holds the tape's last price of that second; strict (0) and with the seconds beside it allowed (-1,0,1). Then writes ALL_gap file, lost seconds only."""
import gzip,json,os,glob,ctypes,datetime as dt,collections,numpy as np,pandas as pd
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
R=r'D:\ApexOptions'; D='2026-12-24'; G=R+rf'\data\recovered\{D}\gap2_1448'; base=dt.datetime(2026,12,24,tzinfo=dt.timezone(dt.timedelta(hours=5,minutes=30))).timestamp(); s=lambda h,m,x:h*3600+m*60+x
tok={x['token']:x['key'] for x in json.load(open('streamed.json'))}; T={}; lastx={}; A,B=s(14,47,0),s(14,51,30); firstrx=[]; lastrx=0
for l in gzip.open(R+rf'\data\ticks\{D}.p2.jsonl.gz','rb'):
    if l[:9]!=b'{"k":"p",': continue
    t=int(l[13:32])/1e9-base
    if t<A-5: continue
    if t>B+5: break
    d=json.loads(l)['d']; k=tok.get(d[0])
    if t<s(14,49,0): lastrx=t
    elif len(firstrx)<1: firstrx.append(t)
    if k and len(d)>2 and isinstance(d[2],(int,float)) and isinstance(d[-2],int):
        tt=int(d[-2]-base)
        if A<=tt<=B: T.setdefault(k,{}).setdefault(tt,[]).append(float(d[2]))
print('last message before the drop',lastrx-s(14,48,0),'s after 14:48:00; first after',firstrx[0]-s(14,50,0),'s after 14:50:00 (laptop clock)')
sx=sorted(T['NIFTY|SPOT']); g0=max(q for q in sx if q<s(14,49,0)); g1=min(q for q in sx if q>s(14,49,0)); print('NIFTY spot exchange time: last before',dt.timedelta(seconds=g0),'first after',dt.timedelta(seconds=g1))
rows=[]; allg=[]; late=0; nob={}
for f in sorted(glob.glob(G+r'\*.parquet')):
    b=os.path.basename(f)[:-8]
    if b.startswith('ALL'): continue
    df=pd.read_parquet(f); key=next((k for k in tok.values() if k.replace('|','_')==b),b); v=T.get(key,{})
    if not len(df): rows.append((key,0,0,0,0,0.,0.)); continue
    t=pd.to_datetime(df.datetime); sec=(t.dt.hour*3600+t.dt.minute*60+t.dt.second).to_numpy(); h,l,c=(pd.to_numeric(df[k]).to_numpy() for k in('high','low','close')); m={int(q):i for i,q in enumerate(sec)}
    n=ok=wide=0; dev=[]
    for q,pv in v.items():
        if g0-1<q<g1+1: continue
        if q not in m: nob[key.split('|')[1]]=nob.get(key.split('|')[1],0)+1; continue
        px=pv[-1]; i=m[q]; n+=1; ok+=l[i]-1e-6<=px<=h[i]+1e-6; dev.append(max(0,l[i]-px,px-h[i])/px*1e4)
        z=[m[q+j] for j in(-1,0,1) if q+j in m]; wide+=l[z].min()-1e-6<=px<=h[z].max()+1e-6
    late+=sum(g0<q<g1 for q in v)
    g=(sec>g0)&(sec<g1); rows.append((key,int(g.sum()),n,ok,wide,max(dev,default=0.),c[g].max()-c[g].min() if g.any() else 0.))
    q=df[g].copy(); q.insert(0,'key',key); q['source']='broker 1-second history, fetched 24 Dec evening after the 14:48 feed drop'; allg.append(q)
X=pd.concat(allg,ignore_index=True); X.to_parquet(G+r'\ALL_gap_144806_145031.parquet'); K=collections.defaultdict(list)
for r in rows: K['index/VIX' if r[0].endswith('SPOT') else 'index future' if r[0].endswith('FUT') and 'NIFTY' in r[0] else 'option' if 'OPT' in r[0] else 'stock/stock future'].append(r)
for k,v in K.items():
    N=sum(r[2] for r in v); print(k,len(v),'contracts | no lost second with a price:',[r[0] for r in v if not r[1]],'| lost seconds with a price, median',np.median([r[1] for r in v]),'| overlap seconds',N,'inside',sum(r[3] for r in v),'inside with neighbour seconds',sum(r[4] for r in v),'| worst miss %.3f %%'%(max(r[5] for r in v)/100))
print('tape seconds in the overlap for which the broker had no row, by kind',nob); print('files',len(rows),'rows in lost seconds',len(X),'| tape prices with an exchange time inside the lost seconds:',late)
for r in rows:
    if r[0] in('NIFTY|SPOT','NIFTY|FUT','BANKNIFTY|SPOT','INDIAVIX|SPOT') or ('2026-12-29' in r[0] and r[0].split('|')[3] in('25300','25350')): print(r)
