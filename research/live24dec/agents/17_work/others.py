"""Agent 17: trades of every book entered at or after 12:50:33 on 24 Dec, losers first."""
import json,sys
sys.stdout.reconfigure(encoding='utf8')
d=json.load(open(r'D:/ApexOptions/data/paper/2026-12-24.json',encoding='utf8'))
A=1798096833; rows=[]
for b,v in d.items():
    for t in v['trades']:
        if t['t_in']>=A: rows.append((b,t['time_in'],t.get('time_out'),t['rr'],t['strike'],t['entry'],t.get('exit'),t.get('ret_pct'),t.get('net_rs'),t.get('pnl_rs'),(t.get('reason') or '')[:45],t.get('why','')[:60]))
    if v.get('pos'): print('OPEN',b)
rows.sort(key=lambda r:(r[7] if r[7] is not None else 0))
L=[r for r in rows if (r[7] or 0)<=0]
print(len(rows),'trades',len({r[0] for r in rows}),'books; losers',len(L),'winners',len(rows)-len(L),'mean %',round(sum(r[7] for r in rows)/len(rows),2))
import collections
by=collections.defaultdict(list)
for r in rows: by[r[0]].append(r)
for b,rs in sorted(by.items(),key=lambda x:sum(r[7] for r in x[1])):
    print(f"{b:24s} n{len(rs)} lost {sum(r[7]<=0 for r in rs)} won {sum(r[7]>0 for r in rs)} sum% {sum(r[7] for r in rs):+.1f} rs {sum(r[9] for r in rs):+.0f}",' '.join(f"{r[1][:5]}-{(r[2] or '')[:5]}{r[3]}{r[7]:+.1f}" for r in rs[:5]))
dist=collections.OrderedDict()
for r in rows: dist.setdefault((r[1][:5],r[3],r[4]),[]).append(r[7])
print('distinct minute/contract entries',len(dist),'losing',sum(sum(v)/len(v)<=0 for v in dist.values()))
