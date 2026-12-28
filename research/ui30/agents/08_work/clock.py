"""Share of trade prints stamped later than the laptop clock when received, from the raw tape (k=p: recv t ns; d[17..] exchange second)."""
import gzip,json,sys,itertools,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30))
f=sys.argv[1];start=int(sys.argv[2]);N=300000
ahead=collections.Counter();n=0;ds=[]
with gzip.open(f,'rt',encoding='utf-8',errors='replace') as h:
    for l in itertools.islice(h,start,start+N):
        try:r=json.loads(l)
        except: continue
        if r.get('k')!='p':continue
        d=r['d']; lt=[x for x in d if type(x) in(int,float) and 1.79e9<x<1.8e9]
        if not lt: continue
        if n==0:print('from',datetime.fromtimestamp(r['t']/1e9,IST))
        ds.append(r['t']/1e9-lt[0]);n+=1;last=r['t']
print('to',datetime.fromtimestamp(last/1e9,IST));ds.sort()
print('prints',n,'age p5 %.2f p50 %.2f p95 %.2f'%tuple(ds[int(n*q)] for q in(.05,.5,.95)),'stamped ahead of laptop clock %.1f%%'%(100*sum(x<0 for x in ds)/n))
