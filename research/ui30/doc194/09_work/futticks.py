# NIFTY future quote packets + chain polls of one day -> small file (one pass, no engine)
import gzip,json,sys,zlib
day,out=sys.argv[1:3]; tok='"4.1!58875"'; n=c=0
with open(out,'w') as g:
    for p in (f'data/ticks/{day}.jsonl.gz',f'data/ticks/{day}.p2.jsonl.gz',f'data/ticks/{day}.p3.jsonl.gz'):
        try:f=gzip.open(p,'rt',encoding='utf-8')
        except OSError:continue
        try:
            for l in f:
                k=l[6]
                if k=='p':
                    if tok not in l[30:70]:continue
                    r=json.loads(l);d=r['d']
                    if len(d)!=23:continue
                    g.write(json.dumps(['p',r['t']/1e9,d[2],d[3],d[4],d[14],d[21],d[22],d[6],d[8]])+'\n');n+=1
                elif l[:12]=='{"k":"chain"':
                    r=json.loads(l);d=r['d']
                    g.write(json.dumps(['c',r['t']/1e9,d['expiry'],{a:[b.get('call'),b.get('put')] for a,b in d['oi'].items()},{a:b for a,b in d.items() if a not in('oi','expiry')}])+'\n');c+=1
        except (EOFError,OSError,zlib.error) as e:print(p,type(e).__name__)
print(day,n,c)
