import json,sys,urllib.request as u
d=json.load(u.urlopen('http://127.0.0.1:8843/api/state'))
ks=sys.argv[1].split(',')
for k in ks: print(k,'=',json.dumps(d.get(k),ensure_ascii=False)[:2600])
print(d['now'],d['phase'])
