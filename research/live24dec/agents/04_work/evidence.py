# Halted seconds in the 24 Dec page-evidence file, by guard reason; 09:15-15:30
import json,collections,datetime as D,re
rows=[]
for l in open('D:/ApexOptions/data/evidence/2026-12-24.jsonl',encoding='utf-8'):
    try:d=json.loads(l)
    except Exception:continue
    rows.append((d['at'],d['received'],bool(d.get('halted')),d.get('guard'),d.get('recovery'),d['gaps'],d['ageRejected'],d['reading'][3] if d.get('reading') else None,d['reading'][1] if d.get('reading') else None,d.get('stream')))
rows.sort()
h=lambda t:D.datetime.fromtimestamp(t).strftime('%H:%M:%S')
o=D.datetime(2026,12,24,9,15).timestamp();c=D.datetime(2026,12,24,15,30).timestamp()
s=[r for r in rows if o<=r[0]<=c]
print('rows',len(rows),'in session',len(s))
n=collections.Counter();secs=collections.Counter()
for a,b in zip(s,s[1:]):
    k='OK' if not a[2] else 'halt: '+re.sub(r'\d+','#',str(a[3])); n[k]+=1; secs[k]+=min(b[0]-a[0],5)
for k in n:print(k,n[k],round(secs[k]))
print('--episodes of halt')
e=None
for r in s+[(c,c,False)+(None,)*7]:
    if r[2] and not e:e=[r[0],r[0],set()]
    if r[2]:e[1]=r[0];e[2].add(re.sub(r'\d+','#',str(r[3])))
    elif e:
        print(h(e[0]),h(e[1]),round(r[0]-e[0]),e[2]);e=None
print('--holes >5s between rows')
for a,b in zip(s,s[1:]):
    if b[0]-a[0]>4.5:print(h(a[0]),round(b[0]-a[0],1),b[4])
d=[r[1]-r[0] for r in s];d.sort();print('received-at p50 p99 max min',d[len(d)//2],d[int(len(d)*.99)],d[-1],d[0])
print('cov by hour, ok rows')
z=collections.defaultdict(list)
for r in s:
    if not r[2]:z[h(r[0])[:2]].append(r[8]>=75 if r[8] is not None else False)
for k in z:print(k,len(z[k]),round(sum(z[k])/len(z[k]),2))
