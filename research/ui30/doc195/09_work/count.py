# Section 5.3's table, file 195D and decision point 6, recounted from the extract (one row = one line of the evidence file).
import json,gzip,statistics as st
from collections import Counter,defaultdict
def rows(dd):
    for l in gzip.open(f'ev_{dd}.jsonl.gz','rt'):
        yield json.loads(l)
tot=defaultdict(Counter); med=defaultdict(list); allheld=[]
S=defaultdict(Counter)
for dd in ('23','24'):
    seen_series=set(); prevstamp=0
    for no,at,rec,seq,worker,gb,recov,stream,halted,guard,trade,contract,d,s,gaps,ager,reord,seqr,skip,lev,w0 in rows(dd):
        g=(dd,'held' if trade else 'flat'); c=tot[g]
        c['records']+=1
        if halted: c['paused']+=1; continue
        c['unpaused']+=1
        q,val,pts=d[1],d[2],d[3]
        if q>0:
            c['quality>0']+=1; med[g].append(abs(pts))
            for k in (1,2,3): c[f'|pts|>={k}']+=abs(pts)>=k
            c['q>=.5']+=q>=.5
        elif pts is not None: c['q0 with pts']+=1
        if lev:
            if lev[0] not in seen_series:
                seen_series.add(lev[0]); S[dd]['series']+=1
                S[dd]['series both']+=lev[1] is not None and lev[2] is not None
        if s is None: c['no breakdown']+=1; continue
        c['breakdowns']+=1
        if s.get('fut') is None: c['breakdown without futures']+=1; continue
        c['futures']+=1
        c['candidates>0']+=(s.get('candidates') or 0)>0
        w=s.get('watch_s')
        if w is None: c['watch missing']+=1
        else:
            c['watch<30']+=w<30; c['watch==0']+=w==0; c['watch<60']+=w<60; c['watch>=30']+=w>=30
        sup=s.get('sup_level') is not None; res=s.get('res_level') is not None
        c['sup']+=sup; c['res']+=res; c['both']+=sup and res; c['either']+=sup or res
        c['balance']+=s.get('balance') is not None; c['b30']+=s.get('balance_30s') is not None; c['b5m']+=s.get('balance_5m') is not None
        c['room '+str(s.get('room_status'))]+=1
for g in sorted(tot): 
    print(g); print('  ',dict(tot[g])); print('   median |pts| when quality>0',round(st.median(med[g]),4),'max',round(max(med[g]),4),'n',len(med[g]))
h=[tot[('23','held')],tot[('24','held')]]
print('HELD both days:',{k:h[0][k]+h[1][k] for k in ('unpaused','quality>0','|pts|>=1','|pts|>=2','|pts|>=3','futures','watch<30','room candidate','both','either')})
f=[tot[('23','flat')],tot[('24','flat')]]
print('FLAT both days:',{k:f[0][k]+f[1][k] for k in ('unpaused','quality>0','|pts|>=1','|pts|>=2','|pts|>=3','futures','watch<30','room candidate','both','b30','b5m')})
print('series',{k:dict(v) for k,v in S.items()},'sum',sum(v['series'] for v in S.values()),'both',sum(v['series both'] for v in S.values()))
