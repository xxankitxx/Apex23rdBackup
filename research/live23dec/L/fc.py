"""Live forecasts (data/paper/forecasts_DAY.jsonl) -> fc.pkl: {(day,strike,side): [(issued_t, up, down)]}, plus the p01_select rows tied to a book."""
import json,glob,pickle,collections
s=collections.defaultdict(list);b=[]
for f in sorted(glob.glob('D:/ApexOptions/data/paper/forecasts_*.jsonl')):
    day=f[-16:-6]
    for l in open(f,encoding='utf-8'):
        d=json.loads(l);q=d.get('forecast') or {};p=q.get('pT') or {};a=q.get('pA') or {}
        if '300' not in p:continue
        x=d['instrument'].split('|');k=(day,float(x[-2]),x[-1])
        s[k].append((d['issued_t'],p['300'],a['300'],d['role']))
        if d['role']=='p01_select':b.append((day,(d.get('extra') or {}).get('book'),k[1],k[2],d['issued_t'],p['300'],a['300'],d['decision']))
pickle.dump((dict(s),b),open('D:/ApexOptions/research/live23dec/L/fc.pkl','wb'));print(len(s),sum(map(len,s.values())),len(b))
