import json,sys,time
t0=time.time()
for day in sys.argv[1:]:
    k=n=0
    with open(f'data/evidence/{day}.jsonl','rb') as f, open(f'research/ui30/doc194/06_work/held_{day}.jsonl','w',encoding='utf8') as o:
        for l in f:
            n+=1
            if b'"trade":null' in l or b'"trade"' not in l: continue
            r=json.loads(l)
            if not r.get('trade'): continue
            k+=1
            if k==1: open(f'research/ui30/doc194/06_work/one_{day}.json','w').write(json.dumps(r,indent=0))
            r={x:r.get(x) for x in ('at','received','trade','contract','reading','heldExit','prices','dials','halted','guard','gaps','stream')}|{'v':(r.get('votes') or [None]*6)[2],'d':(r.get('detail') or [None]*6)[2],'c':r.get('controller') and 1}
            o.write(json.dumps(r)+'\n')
    print(day,n,k,time.time()-t0)
