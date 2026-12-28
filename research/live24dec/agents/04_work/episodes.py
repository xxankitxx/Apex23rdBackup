# halt episodes, duration classes by hour (24 Dec evidence file, 09:15-15:30)
import json,collections,datetime as D
rows=[]
for l in open('D:/ApexOptions/data/evidence/2026-12-24.jsonl',encoding='utf-8'):
    try:d=json.loads(l)
    except Exception:continue
    rows.append((d['at'],bool(d.get('halted')),d.get('guard'),(d.get('recovery') or {}).get('why'),d['gaps'],d['ageRejected'],d['received']-d['at'],d['stream'][:2]))
rows.sort(key=lambda r:r[0])
h=lambda t:D.datetime.fromtimestamp(t).strftime('%H:%M:%S')
o=D.datetime(2026,12,24,9,15).timestamp();c=D.datetime(2026,12,24,15,30).timestamp()
s=[r for r in rows if o<=r[0]<=c];ep=[];e=None
for i,r in enumerate(s):
    if r[1] and e is None:e=i
    if (not r[1] or i==len(s)-1) and e is not None:
        ep.append((s[e][0],r[0],{x[2] for x in s[e:i]}));e=None
print('episodes',len(ep),'with guard reason',sum(any(x[2]) for x in ep))
z=collections.defaultdict(list)
for a,b,g in ep:z[h(a)[:4]+'0', 'guard' if any(g) else 'other'].append(b-a)
for k in sorted(z):print(k,len(z[k]),'secs',round(sum(z[k])),'median',sorted(z[k])[len(z[k])//2],'max',round(max(z[k])))
print('before 12:34:',[(h(a),h(b),round(b-a),g) for a,b,g in ep if a<D.datetime(2026,12,24,12,34).timestamp()])
print('guards after:',[(h(a),h(b),round(b-a),g) for a,b,g in ep if any(g)])
print('longest',sorted([(round(b-a),h(a),h(b)) for a,b,g in ep])[-8:])
ok=[];e=None
for i,r in enumerate(s):
    if r[0]<D.datetime(2026,12,24,12,51).timestamp():continue
    if not r[1] and e is None:e=r[0]
    if r[1] and e:ok.append(r[0]-e);e=None
ok.sort();print('clean runs after 12:51:',len(ok),'median',ok[len(ok)//2],'over30s',sum(x>=30 for x in ok),'max',ok[-1])
print('holes >4.5 s',[(h(a[0]),round(b[0]-a[0],1)) for a,b in zip(s,s[1:]) if b[0]-a[0]>4.5])
print('first/last counters',s[0][4:],s[-1][4:]);print('why',collections.Counter(r[3] for r in s))
prev=None
for r in s:
    if prev and r[5]!=prev[5]:print('ageRejected',h(r[0]),prev[5],'->',r[5],round(r[6],2))
    prev=r
