# What the evidence itself says: workers, builds, recovery counters, stream keys, guards, pauses.
import json,gzip,datetime
from collections import Counter
T=lambda x:datetime.datetime.fromtimestamp(x,datetime.timezone(datetime.timedelta(hours=5,minutes=30))).strftime('%H:%M:%S')
for dd in ('23','24'):
    prev=None; print('=====',dd)
    R=[json.loads(l) for l in gzip.open(f'ev_{dd}.jsonl.gz','rt')]
    print('first',T(R[0][1]),'last',T(R[-1][1]),'rows',len(R),'dup seconds',len(R)-len({int(r[1]) for r in R}))
    for r in R:
        no,at,rec,seq,worker,gb,recov,stream,halted,guard,trade=r[:11]
        k=(worker[-6:],gb,recov['hard'],recov['soft'],recov['why'],stream[0],stream[1])
        if prev and k!=prev[0]:
            print(T(at),'dt',round(at-prev[1],2),'seq+',seq-prev[2],k,'halted',halted,'guard',guard,'| ageRej',r[15],'gaps',r[14],'reord',r[16],'seqR',r[17],'skip',r[18])
        elif not prev: print(T(at),k,'halted',halted,'guard',guard)
        prev=(k,at,seq)
    print('halted rows by guard',Counter((r[8],(r[9] or '')[:34]) for r in R if r[8]).most_common(12))
    d=[b[1]-a[1] for a,b in zip(R,R[1:])]
    print('row gaps >1.6 s',sum(x>1.6 for x in d),'>2.6',sum(x>2.6 for x in d),'>4.5',sum(x>4.5 for x in d),'max',round(max(d),1))
    ds=Counter((b[3]-a[3])//2 for a,b in zip(R,R[1:])); print('publications between rows',sorted(ds.items())[:12])
