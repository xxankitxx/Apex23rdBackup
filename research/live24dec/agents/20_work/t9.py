"""Report 17/06: could Pullback have had a signal 12:16-14:45? My own widest reading: recovered second highs and lows, tape prints, 45-min window, any 60-point ordered move then half given back. No other gate."""
import pickle,pandas as pd,numpy as np,gzip,json
S={}
for f in('2026-12-24','2026-12-24.p2'):
    try:
        for l in gzip.open(f'D:/ApexOptions/data/ticks/{f}.jsonl.gz','rb'):
            if l[:8]==b'{"k":"p"' and b'"4.1!NIFTY 50"' in l[33:60]:
                d=json.loads(l)['d'];S.setdefault(int(d[-2]),[]).append(float(d[2]))
    except EOFError:pass
d=pd.read_parquet('D:/ApexOptions/data/recovered/2026-12-24/ALL_gap_123328_125033.parquet');d=d[d.key=='NIFTY|SPOT']
for x in d.itertuples():
    t=int(pd.Timestamp(x.datetime+'+05:30').timestamp());S.setdefault(t,[]).extend([float(x.high),float(x.low),float(x.close)])
print('fields',d.columns.tolist()[:8],'sample',d.iloc[0].to_dict() if len(d) else None)
T=np.array(sorted(S));b=1798083900-33300;H=lambda t:'%02d:%02d:%02d'%((t-b)//3600,(t-b)%3600//60,(t-b)%60)
hi=np.array([max(S[t]) for t in T]);lo=np.array([min(S[t]) for t in T]);mx=0;hit=[]
for i in np.flatnonzero((T>=b+12*3600+16*60)&(T<b+14*3600+45*60)):
    j=np.searchsorted(T,T[i]-2700);h=hi[j:i+1];l=lo[j:i+1];ih=h.argmax();il=l.argmin();r=h[ih]-l[il]
    if T[i]<b+13*3600+30*60+48:mx=max(mx,r)
    give=(h[ih]-lo[i])/r if ih>il else (hi[i]-l[il])/r
    if r>=60 and give>=.5:hit.append((H(int(T[i])),'call' if ih>il else 'put',round(r,1),round(give,2)))
print('largest 45-minute range 12:16 to 13:30:47: %.1f'%mx,'| seconds with a 60-point move half given back:',len(hit),hit[:3],hit[-2:])
