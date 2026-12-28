import json,sys
sys.stdout.reconfigure(encoding='utf8')
for f in ('out2_flat_1536','out2_held_1920','out2_flat_1366'):
    r=json.load(open(f+'.json',encoding='utf8')); print('##',f,r['at'],r['head'])
    for n in('cut','dim','overlap'):
        print(n)
        for x in r[n]: print('  ',str(x)[:210])
    seen=[x for x in r['small']]
    if f=='out2_flat_1366': print([ (x[0].split('>')[-1],x[1],x[2]) for x in seen][-32:])
    if 'flat_1366' in f: print(r['secs'])
