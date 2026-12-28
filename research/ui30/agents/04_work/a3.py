import pickle,json,time
from collections import Counter
hm=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
N=['anchor','stocks','flow','position','structure','sellers']; B=[15,20,30,12,15,8]
D=pickle.load(open('slim.pkl','rb'))
for d,R in D.items():
  for lab,X in(('HELD',[r for r in R if r['trade']]),('FLAT live (no pause, queue ready)',[r for r in R if not r['trade'] and not r['halted'] and r['detail'][2][1]>0])):
    L=[r for r in X if not r['halted'] and r['reading'][1]<75]
    print(d,lab,len(X),'cov<75',len(L),'mean points missing',{n:round(sum(B[i]*(1-r['detail'][i][1]) for r in L)/max(1,len(L)),1) for i,n in enumerate(N)},'biggest loss',Counter(max((B[i]*(1-r['detail'][i][1]),N[i]) for i in(0,1,2,3,5))[1] for r in L), 'all rows mean cov',round(sum(r['reading'][1] for r in X)/len(X),1))
    ov=max([B[4]*r['detail'][4][1] for r in X if r['detail'][4][1]],default=0); print('   structure most covered ever',round(ov,1),'of 15')
  h=[r for r in R if r['trade'] and r['halted']];print('held pause',hm(h[0]['at']),hm(h[-1]['at']),h[0]['trade'])
  k=0
  prev=None
  for r in R:
    if r['trade'] and r['trade']!=prev: print('fill',hm(r['trade'][1]),'received lag %.2f'%(r['received']-r['at']))
    prev=r['trade'] or prev
  f=[r for r in R if not r['trade']]
  print('flat halted spans');s=None;last=None
  for r in f:
    if r['halted']:
      if s is None or r['at']-last>5:
        if s: print('  ',hm(s),hm(last),n,g)
        s=r['at'];n=0;g=None
      last=r['at'];n+=1;g=g or r['guard'] or 'activity '+json.dumps(r['activity'])
  if s: print('  ',hm(s),hm(last),n,g)
  noq=[r for r in f if not r['halted'] and not r['detail'][2][1]]
  print('flat no queue by hour',Counter(hm(r['at'])[:2] for r in noq)); print('biggest gaps',sorted([(round(b['at']-a['at'],1),hm(a['at'])) for a,b in zip(R,R[1:])],reverse=True)[:6])
  # flat P1
  if d=='23':
    c=Counter()
    for l in open('../../../../data/evidence/2026-12-23.jsonl',encoding='utf8'):
      if '"trade":null' not in l: continue
      r=json.loads(l); v=r.get('votes')
      if not v: continue
      c['n']+=1; ok=v[2].get('own_response') is not None and v[2].get('top_bid') is not None
      c['score rec']+=r['reading'][2] is not None; c['score sweep']+= bool((ok or r['reading'][4]) and r['reading'][1]>=75 and not r['halted'] and r['detail'][2][1]>0); c['net cov25']+= (not r['halted'] and r['reading'][1]>=25)
    print('flat 23 sampled every 5 s',c)
  print('flat cov>=25',sum(not r['halted'] and r['reading'][1]>=25 for r in f),len(f))
