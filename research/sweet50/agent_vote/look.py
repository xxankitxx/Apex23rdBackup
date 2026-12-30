import sys; sys.path.insert(0,'D:/ApexOptions/research/sweet50'); import bench, numpy as np
from collections import defaultdict
P=bench.load(); print(P.keys(), len(P['days']))
B=defaultdict(list)
for d in P['days']:
    for r in P['data'][d]['rows']: B[r[1]].append((d,float(r[3][0]),r))
print(len(B), sum(map(len,B.values())))
for b,v in sorted(B.items(), key=lambda z:-len(z[1])):
    a=np.array([x[1] for x in v]); q=np.array([[float(y) for y in x[2][3]] for x in v])
    print(f"{b:18} n {len(a):4} days {len(set(x[0] for x in v)):2} won {100*(a>0).mean():3.0f} avg {a.mean():+5.1f} med0 {np.median([x[2][0]//60 for x in v]):.0f} +10 {q[:,4].mean():+.1f}", end=' | ' if hash(b)%1 else '\n')
bench_line=bench.line("pair",bench.stat(bench.run(bench.pair))); print(bench_line)
