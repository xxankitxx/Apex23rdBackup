"""For the contract and second of each live fill: what the live forecaster had and under which tag."""
import json,datetime as D
T=[('25450|PE','09:28'),('25400|PE','10:00'),('25400|PE','11:06'),('25350|CE','11:45')]
import glob
J=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json',encoding='utf-8'))
tr=J['conductor']['trades']
for t in tr: print(t.get('src'),t['key'],D.datetime.fromtimestamp(t['t_in']).time(),D.datetime.fromtimestamp(t['t_out']).time(),t.get('ret_pct'),t.get('net_rs'))
rows=[json.loads(l) for l in open('D:/ApexOptions/data/paper/forecasts_2026-12-24.jsonl',encoding='utf-8')]
import collections
print(collections.Counter((r['role'],(r.get('extra') or {}).get('tag')) for r in rows).most_common(30))
for t in tr:
    k='|'.join(t['key'].split('|')[-2:])
    print('##',t['key'],round(t['t_in'],1))
    for r in rows:
        if r['instrument']==k and -70<=r['issued_t']-t['t_in']<=130:
            f=r['forecast']; print('  %+.0fs'%(r['issued_t']-t['t_in']),r['role'],r.get('extra',{}).get('tag'),r.get('extra',{}).get('exe'),{q:(f or {}).get(q,{}).get('300') if f else None for q in('pT','pA')})
