import json,collections
c=collections.Counter()
for l in open('data/evidence/2026-12-24.jsonl',encoding='utf8'):
    r=json.loads(l)
    if r['at']<1798096860 or r['halted']: continue
    d=r['detail']; av=not d[0][1]; lvp='Fresh option' in d[4][4]; lv=not d[4][1]
    c['n']+=1; c['av']+=av; c['lvprice']+=lvp; c['both price']+=av and lvp; c['av or lvp']+=av or lvp; c['st']+=not d[1][1]
print(c)
