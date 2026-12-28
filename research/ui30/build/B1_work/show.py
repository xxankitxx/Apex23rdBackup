import json,sys
last=None
for l in open(sys.argv[1],encoding='utf8'):
    r=json.loads(l)
    if 'RELOAD' in r: print('---- RELOAD'); continue
    if 'error' in r or 'tot' not in r: print(r); continue
    print(f"{r['t']:6.1f} {r['st']:8s} {r['tot']:>4s} {r['w'] or '-':15s} n{r['n']} age {r['age']} | {r['note'][:44]:44s} | dom {r['dom']} |", ' '.join(x for x in r['rows'].split(' | ')) if len(sys.argv)>2 else '')
    if len(sys.argv)>3: print('        ',r['ev'],'##',r['head'],'##',r['proof'])
