import gzip,json,sys,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30)); T=lambda x:datetime.fromtimestamp(x,IST).strftime('%H:%M:%S')
out={}
for day,fs in (('2026-12-23',['2026-12-23.jsonl.gz']),('2026-12-24',['2026-12-24.jsonl.gz','2026-12-24.p2.jsonl.gz'])):
    pts=[]
    for f in fs:
        with gzip.open('D:/ApexOptions/data/ticks/'+f,'rt',encoding='utf8',errors='replace') as h:
            try:
                for l in h:
                    if '4.1!NIFTY 50"' not in l[:60] or not l.startswith('{"k":"p"'): continue
                    r=json.loads(l); d=r['d']; lt=[x for x in d[1:] if isinstance(x,(int,float)) and 1.7e9<x<1.9e9]
                    if lt: pts.append((r['t']/1e9,r['t']/1e9-lt[-1]))
            except EOFError: pass
    out[day]=pts
    print(day,len(pts),pts[:2])
    for lo,hi in ((9.25,12.55),(12.84,15.74)):
        base=datetime(2026,12,int(day[-2:]),tzinfo=IST).timestamp()
        p=[(t,g) for t,g in pts if base+lo*3600<=t<=base+hi*3600]
        g=sorted(x[1] for x in p)
        if not g: continue
        q=lambda a:round(g[int(a*(len(g)-1))],2)
        print(f'  {lo}-{hi} n',len(g),'lag min/p1/p50/p99/max',q(0),q(.01),q(.5),q(.99),q(1),'>5',sum(x>5 for x in g),'<0',sum(x<0 for x in g),'<-5',sum(x<-5 for x in g))
        for name,bad in (('old 0..5',lambda x:x<0 or x>5),('now -5..5',lambda x:x<-5 or x>5)):
            runs=[];s=None
            for t,x in p:
                if bad(round(x,1)):
                    if s is None:s=t
                elif s is not None: runs.append(t-s);s=None
            r=sorted(runs); print('   ',name,'runs',len(r),'total s',round(sum(r)),'median',r and round(r[len(r)//2],1),'max',r and round(r[-1],1))
json.dump(out,open('D:/ApexOptions/research/ui30/agents/03_work/lag.json','w'))
