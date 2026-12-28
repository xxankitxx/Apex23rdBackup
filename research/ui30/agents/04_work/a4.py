import pickle,time
from collections import Counter
D=pickle.load(open('slim.pkl','rb'))
hm=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
R=D['24']
for a,b in(('10:00','12:30'),('12:55','14:05'),('14:06','14:59'),('15:00','15:40')):
    X=[r for r in R if a<=hm(r['at'])[:5]<=b]; g=sorted(r['received']-r['at'] for r in X)
    print(a,b,len(X),'halt',sum(r['halted'] for r in X),'received-at p5/50/95',[round(g[int(len(g)*q)],2) for q in(.05,.5,.95)])
R=D['23'];X=[r for r in R if '14:15:10'<=hm(r['at'])<='14:19:22']
for r in X[::22]: print(hm(r['at']),round(r['reading'][1],1),[round(q[1],2) for q in r['detail']],[q[4][:50] for q in r['detail'] if q[4]],r['trade'] is not None)
for d in D:
  R=D[d]; runs=[];n=0
  for r in R:
    if r['trade'] and not r['halted'] and r['reading'][1]<75: n+=1
    else:
      if n: runs.append((n,hm(r['at'])));
      n=0
  print(d,'coverage<75 runs',len(runs),sorted(runs,reverse=True)[:6])
