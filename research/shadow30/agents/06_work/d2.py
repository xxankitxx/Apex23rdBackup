import json
d=json.load(open('data/paper/2026-12-17.json',encoding='utf8'))
print(type(d),list(d)[:20] if isinstance(d,dict) else len(d))
b=(d.get('books') or d).get('t28_fill'); print(type(b), list(b)[:40] if isinstance(b,dict) else '')
tr=b.get('trades') or b.get('closed') if isinstance(b,dict) else b
for t in tr[:3]: print({k:(v if len(str(v))<160 else '..'+str(type(v))+str(v)[:120]) for k,v in t.items()})
