"""Agent 08: overlap check (exchange time 12:30:00 to 12:33:27) and joined file for the 20 extra contracts. Same rule as check.py."""
import json,os,pandas as pd
G=r'D:\ApexOptions\data\recovered\2026-12-24\gap1_extra20'; T=json.load(open('tape20.json')); L=json.load(open('extra20.json')); s=lambda h,m,x:h*3600+m*60+x
n=ok=wide=nob=0; dev=0; out=[]
for x in L:
    df=pd.read_parquet(G+'\\'+x['key'].replace('|','_')+'.parquet'); t=pd.to_datetime(df.datetime); sec=(t.dt.hour*3600+t.dt.minute*60+t.dt.second).to_numpy(); l,h=(pd.to_numeric(df[c]).to_numpy() for c in('low','high')); m={int(q):i for i,q in enumerate(sec)}
    for q,px in T.get(x['key'],{}).items():
        q=int(q)
        if q>s(12,33,27): continue
        if q not in m: nob+=1; continue
        i=m[q]; n+=1; ok+=l[i]-1e-6<=px<=h[i]+1e-6; dev=max(dev,(max(0,l[i]-px,px-h[i]))/px*100); z=[m[q+j] for j in(-1,0,1) if q+j in m]; wide+=l[z].min()-1e-6<=px<=h[z].max()+1e-6
    g=df[(sec>s(12,33,28))&(sec<s(12,50,35))].copy(); g.insert(0,'key',x['key']); g['source']='broker 1-second history, fetched 24 Dec evening after the 12:33 shutdown'; out.append(g)
X=pd.concat(out,ignore_index=True); X.to_parquet(G+r'\ALL_gap_123329_125034.parquet'); print('rows lost seconds',len(X),'fewest/most',min(map(len,out)),max(map(len,out)),'| compared',n,'same second',ok,'neighbour',wide,'worst %.2f %%'%dev,'| tape seconds without a broker row',nob,'| contracts with overlap',len(T))
r=json.load(open('reg_2.json')); k={x['key'] for x in L}
for a,t,d in r:
    if a=='reg': print(int(t//3600),int(t%3600//60),'of the 20 on the list:',len(k&{x['key'] for x in d}))
