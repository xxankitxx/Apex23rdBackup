import json,glob,os,sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np
S=lambda t:int(t[:2])*3600+int(t[3:5])*60+int(t[6:8])-32400
import gzip
for p in sorted(glob.glob('D:/ApexOptions/data/paper/events_2026-*.jsonl')):
    d=p[-16:-6]
    if d<'2026-10-19': continue
    on=None; tot={'09:15-10:00':0,'10:00-15:15':0,'15:15+':0}; n=0; first=''; segs=[]
    gap=0; g0=None; gs=[]
    for l in open(p,encoding='utf-8'):
        e=json.loads(l); t=S(e['t']); x=e['x']
        if 'index not trusted' in x and on is None: on=t; n+=1; first=first or x[25:80]
        elif 'index trusted again' in x and on is not None:
            segs.append((on,t)); on=None
        if e['k']=='GAP':
            if x.startswith('data gap') and g0 is None: g0=t
            elif x.startswith('data back') and g0 is not None: gs.append((g0,t)); g0=None
    if on is not None: segs.append((on,24300))
    for a,b in segs:
        for k,(u,v) in {'09:15-10:00':(900,3600),'10:00-15:15':(3600,22500),'15:15+':(22500,24600)}.items(): tot[k]+=max(0,min(b,v)-max(a,u))
    gg=sum(max(0,min(b,20700)-max(a,900)) for a,b in gs)
    print(d,'index distrusted s',tot,'n',n,first,'| entry pause 09:15-14:45:',gg,'s in',sum(1 for a,b in gs if b>900 and a<20700),'gaps')
