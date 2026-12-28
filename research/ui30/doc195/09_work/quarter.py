# Every "data gap" the engine's guard announced in market hours, by minute of the hour. One count for each day and minute.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import glob,re,json
from collections import Counter,defaultdict
days=defaultdict(list); alld=0
for f in sorted(glob.glob('D:/ApexOptions/data/paper/events_2026-*.jsonl')):
    day=re.search(r'(\d{4}-\d\d-\d\d)',f).group(1); n=0; got=False
    for l in open(f,encoding='utf-8',errors='replace'):
        try: e=json.loads(l)
        except Exception: continue
        t=e.get('t') or ''; got|=('09:20'<=t<='15:30')
        if e.get('k')=='GAP' and str(e.get('x','')).startswith('data gap') and '09:16'<=t<='15:29:59': days[day].append((t,str(e['x'])[10:75]))
    alld+=got
seen=set(); by=Counter(); hour=Counter(); kinds=Counter()
for d,v in days.items():
    for t,x in v:
        kinds[re.sub(r'\d+','N',x)[:40]]+=1
        if 'silent' in x and (d,t[:5]) not in seen: seen.add((d,t[:5])); by[t[3:5]]+=1; hour[(t[3:5]=='45',t[:2])]+=1
print('days with market hours in the file',alld,'| pauses',sum(len(v) for v in days.values()),dict(kinds))
print('feed silent, day and minute counted once:',sum(by.values()),'| by minute of the hour, most first',by.most_common(8))
print('at :45 by hour',{h:n for (q,h),n in sorted(hour.items()) if q})
dd=sorted({d for d,m in seen if m[3:5]=='45'}); print('days with one at :45',len(dd),dd[:3],'...',dd[-12:])
sec=Counter(t[6:8] for d,v in days.items() for t,x in v if t[3:5]=='45' and 'silent' in x); print('seconds past :45 when announced',sorted(sec.items()))
rec=[d for d in sorted(days) if d>='2026-12-07']; 
for d in rec: print(d,[t for t,x in days[d] if 'silent' in x])
