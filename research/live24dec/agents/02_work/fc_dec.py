import json
rows=[json.loads(l) for l in open('D:/ApexOptions/data/paper/forecasts_2026-12-24.jsonl',encoding='utf-8') if '"sample"' in l]
for k,t in (('25500|PE',1798085753.3),('25400|PE',1798090850.3),('25350|CE',1798094759.5),('25450|PE',1798088207.4)):
    a=[(round(r['issued_t']-t),(r.get('extra') or {}).get('tag')) for r in rows if r['instrument']==k and -100<r['issued_t']-t<20]
    others=[(r['instrument'],(r.get('extra') or {}).get('tag')) for r in rows if -20<r['issued_t']-t<=0]
    print(k,a,others)
