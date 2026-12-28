import json,sys,glob,re
sys.stdout.reconfigure(encoding='utf8')
O={f[4:-5]:json.load(open(f,encoding='utf8')) for f in glob.glob((sys.argv[2] if len(sys.argv)>2 else "out_")+"*.json")}
for k,r in O.items(): print(k,'first w/n',r['words'],r['nums'],'page w/n',r['pw'],r['pn'],'doc',r['doc'],'hs',r['hscroll'],'cut',len(r['cut']),'small',len(r['small']),'dim',len(r['dim']),'ov',len(r['overlap']),json.dumps(r['at']))
k=sys.argv[1]
r=O[k]
for s in r['secs']: print(s)
for n in ('cut','small','dim','overlap'):
  print('==',n)
  for x in r[n][:60]: print(x)
