# How long is the futures price without a new trade, second by second, on the recorded packets? (age of the last trade at each whole second, 09:15 to 15:30)
import json,sys,datetime
for d in ('2026-12-23','2026-12-24'):
    o=datetime.datetime.fromisoformat(d+'T09:15:00+05:30').timestamp(); ev=[json.loads(l) for l in open(f'{sys.argv[1]}/fut_{d}.jsonl') if l.startswith('["p"')]; ev=[e for e in ev if e[6]>=o]
    i=0; ltt=None; A=[]
    for t in range(int(o)+2,int(o)+22500):
        while i<len(ev) and ev[i][1]<=t: ltt=max(ltt or 0,ev[i][6]); i+=1
        if ltt: A.append(t-ltt)
    n=len(A); print(d,'seconds',n,'| last trade older than 5 s',f'{100*sum(a>5 for a in A)/n:.1f} %','| than 10 s',f'{100*sum(a>10 for a in A)/n:.1f} %','| than 15 s',f'{100*sum(a>15 for a in A)/n:.2f} %','| than 30 s',f'{100*sum(a>30 for a in A)/n:.2f} %','| oldest',max(A))
