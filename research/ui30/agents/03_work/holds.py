import json,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30)); TT=lambda x:datetime.fromtimestamp(x,IST).strftime('%H:%M:%S')
N=['AVWAP','Nifty50','Queue','OI','S&R','Seller']
for day in ('2026-12-23','2026-12-24'):
    R=[json.loads(l) for l in open(f'D:/ApexOptions/data/evidence/{day}.jsonl',encoding='utf8')]
    by=collections.OrderedDict()
    for r in R:
        if r.get('trade'): by.setdefault((r['trade'][0],r['trade'][1]),[]).append(r)
    def score(r):
        if r['reading'][2] is not None: return True
        v=(r.get('votes') or [None]*3)[2] or {}
        # 24 Dec size rule (sweep) applied to the recorded inputs, as tests/live187_flicker_measure.cjs does
        return r['reading'][1]>=75 and (r['detail'][2][1] or 0)>0 and v.get('own_response') is not None and isinstance(v.get('top_units'),int) and v['top_units']>=1 and bool(v.get('qty'))
    def sw(ok,H,guard):
        n=0;off=0
        for rs in by.values():
            keep=None;last=None
            for r in rs:
                if r['halted']:
                    s=False if guard=='blank' else (keep is not None and r['at']-keep<=H)
                    if guard=='blank': keep=None
                elif ok(r): s=True;keep=r['at']
                else: s=keep is not None and r['at']-keep<=H
                if last is not None and s!=last:n+=1
                off+=not s;last=s
        return n,off
    print('==',day,'held seconds',sum(map(len,by.values())))
    print(' score number: hold -> (on/off changes, records with no number)')
    for H in (0,5,10,15,20,25,30,35,45,60): print('  ',H,'v3 pause blanks:',sw(score,H,'blank'),' kept through pause:',sw(score,H,'keep'))
    for i,nm in enumerate(N):
        ok=lambda r,i=i:(r['detail'][i][1] or 0)>0
        print(' row',nm,{H:sw(ok,H,'keep') for H in (0,5,30,60,90,105,120)},'v3',sw(ok,0,'blank'))
    # gaps lengths excluding guard with cause
    g=collections.defaultdict(list)
    for rs in by.values():
        for i in range(-1,6):
            s=None;why=None
            for r in rs:
                o=score(r) if i<0 else (r['detail'][i][1] or 0)>0
                if not o and s is None: s=r['at'];why='guard' if r['halted'] else ('score' if i<0 else N[i]+': '+(r['detail'][i][4] or '')[:32])
                if not o and r['halted']: why='guard'
                if o and s is not None: g[('score ' if i<0 else '')+why].append(round(r['at']-s,1));s=None
            if s is not None: g['to end of trade '+why].append(round(rs[-1]['at']-s,1))
    for k,v in g.items(): v.sort(); print('  gap',k,len(v),'median',v[len(v)//2],'p95',v[min(len(v)-1,int(.95*len(v)))],'max',v[-1], v if len(v)<6 else '')
# premium panel height changes, afternoon of 24 Dec
p=None;c=0;n=0
for l in open('D:/ApexOptions/data/paper/readings_2026-12-24.jsonl',encoding='utf8'):
    r=json.loads(l); q=json.dumps(r.get('premium')); n+=1
    if p is not None and q!=p:c+=1
    p=q
print('premium-held-up flags changed',c,'of',n,'minutes; last',p)
